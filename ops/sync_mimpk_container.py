"""Run the approved content merge inside the existing Django container."""

import hashlib
import io
import json
import os
import stat
import sys
import tarfile
from pathlib import Path, PurePosixPath
from tempfile import NamedTemporaryFile, TemporaryFile
from urllib.parse import quote
from urllib.request import ProxyHandler, build_opener
from uuid import uuid4
from zipfile import ZipFile

import django
from django.apps import apps
from django.conf import settings
from django.db import connection, transaction
from PIL import Image


def path_under(root, name, *, create_dirs=False):
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or path.as_posix() != name or "\\" in name:
        raise RuntimeError(f"Unsafe media path: {name!r}")
    parent = root
    for part in path.parts[:-1]:
        parent = parent / part
        if create_dirs:
            parent.mkdir(mode=0o755, exist_ok=True)
        if not stat.S_ISDIR(parent.lstat().st_mode):
            raise RuntimeError(f"Expected a real media directory: {parent}")
        if create_dirs and not os.access(parent, os.W_OK | os.X_OK):
            raise RuntimeError(f"Django cannot write to {parent}")
    return parent / path.name


def file_hash(path):
    if not stat.S_ISREG(path.lstat().st_mode):
        raise RuntimeError(f"Expected a regular media file: {path}")
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def install_media(bundle, plan):
    root = Path(settings.MEDIA_ROOT)
    if (root != Path("/srv/media") or root.is_symlink() or os.getuid() != 10001
            or os.getgid() != 10001 or not os.access(root, os.W_OK | os.X_OK)):
        raise RuntimeError("Django media user or volume configuration differs from Compose.")
    for name, info in plan["target_media"].items():
        if file_hash(path_under(root, name)) != info["sha256"]:
            raise RuntimeError(f"Media volume changed since backup: {name}")

    result = {"copied": [], "reused": [], "alternate_paths": {}, "nginx_files_verified": 0}
    seen = set()
    with bundle.open("media.tar") as data, tarfile.open(fileobj=data, mode="r|") as archive:
        for member in archive:
            if member.isdir():
                continue
            name = PurePosixPath(member.name).as_posix()
            excluded_hash = plan["excluded_media"].get(name)
            if not member.isfile() or (name not in plan["media"] and not excluded_hash) or name in seen:
                raise RuntimeError(f"Unexpected archive entry: {member.name}")
            seen.add(name)
            with archive.extractfile(member) as source:
                payload = source.read()
            if excluded_hash:
                if hashlib.sha256(payload).hexdigest() != excluded_hash:
                    raise RuntimeError(f"Excluded media checksum mismatch: {name}")
                continue
            spec = plan["media"][name]
            if hashlib.sha256(payload).hexdigest() != spec["sha256"]:
                raise RuntimeError(f"Backup media checksum mismatch: {name}")
            if PurePosixPath(name).suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif", ".ico"}:
                with Image.open(io.BytesIO(payload)) as image:
                    image.verify()
            destination = spec["destination"]
            path = path_under(root, destination, create_dirs=True)
            if spec["exists"]:
                if file_hash(path) != spec["sha256"]:
                    raise RuntimeError(f"Existing media checksum mismatch: {destination}")
                result["reused"].append(destination)
            else:
                with NamedTemporaryFile(dir=path.parent, prefix=".sync-", delete=False) as stage:
                    stage_path = Path(stage.name)
                    try:
                        stage.write(payload)
                        stage.flush()
                        os.fchmod(stage.fileno(), 0o644)
                        os.fsync(stage.fileno())
                        os.link(stage_path, path)
                    finally:
                        stage_path.unlink()
                result["copied"].append(destination)
            if name != destination:
                result["alternate_paths"][name] = destination
    if seen != (set(plan["media"]) | set(plan["excluded_media"])):
        raise RuntimeError("Missing file in local media backup.")
    return result


def check_nginx(plan, media_result):
    opener = build_opener(ProxyHandler({}))
    media_urls = {}
    for spec in plan["media"].values():
        media_urls["/media/" + quote(spec["destination"])] = spec["sha256"]
    for reference in plan["references"]["media"]:
        value = reference["value"]
        if value in plan["media"] and reference["model"] != "Fasilitas":
            continue
        if value in plan["target_media"]:
            media_urls[reference["url"]] = plan["target_media"][value]["sha256"]
    for url, expected_hash in media_urls.items():
        with opener.open("http://frontend" + url, timeout=10) as response:
            if response.status != 200 or hashlib.file_digest(response, "sha256").hexdigest() != expected_hash:
                raise RuntimeError(f"Nginx served unexpected data: {url}")
        media_result["nginx_files_verified"] += 1
    public_urls = {ref["url"]: ref.get("sha256") for ref in plan["references"]["public"]}
    for url, expected_hash in public_urls.items():
        with opener.open("http://frontend" + url, timeout=10) as response:
            if response.status != 200 or not response.headers.get_content_type().startswith("image/"):
                raise RuntimeError(f"Nginx did not serve an image: {url}")
            payload = response.read()
            if expected_hash and hashlib.sha256(payload).hexdigest() != expected_hash:
                raise RuntimeError(f"Nginx served a different public asset: {url}")
            with Image.open(io.BytesIO(payload)) as image:
                image.verify()
        media_result["nginx_files_verified"] += 1


def sequence(cursor, model, *, repair):
    meta = model._meta
    cursor.execute(
        """
        SELECT n.nspname, c.relname, s.seqincrement, s.seqmax, s.seqcycle, s.seqcache
        FROM pg_class c
        JOIN pg_namespace n ON n.oid = c.relnamespace
        JOIN pg_sequence s ON s.seqrelid = c.oid
        WHERE c.oid = pg_get_serial_sequence(%s, %s)::regclass
        """,
        [meta.db_table, meta.pk.column],
    )
    row = cursor.fetchone()
    if not row:
        raise RuntimeError(f"Missing PostgreSQL sequence: {meta.db_table}")
    schema, name, increment, limit, cycle, cache = row
    if increment != 1 or cycle or cache != 1:
        raise RuntimeError(f"Unexpected PostgreSQL sequence settings: {meta.db_table}")
    key = ".".join(connection.ops.quote_name(part) for part in (schema, name))
    cursor.execute(f"SELECT last_value, is_called FROM {key}")
    last_value, is_called = cursor.fetchone()
    largest = model._base_manager.order_by("-pk").values_list("pk", flat=True).first() or 0
    next_pk = last_value + int(is_called)
    if next_pk <= largest and repair:
        next_pk = largest + 1
        if next_pk <= limit:
            cursor.execute(f"ALTER SEQUENCE {key} RESTART WITH {next_pk:d}")
    if next_pk <= largest or next_pk > limit:
        raise RuntimeError(f"Unsafe next ID for {meta.db_table}")
    return next_pk


def fields_for(model, source, info, mapping, media):
    values = {field: value for field, value in source.items() if field != "id"}
    for field, related in info["foreign_keys"].items():
        if values[field] is not None:
            values[field] = mapping[related][values[field]]
    for field in info["file_fields"]:
        if values[field] in media:
            values[field] = media[values[field]]["destination"]
    converted = {
        f.attname: f.to_python(values[f.attname])
        for f in model._meta.concrete_fields if f.attname in values and f.get_internal_type() in {
            "DateField", "DateTimeField",
        }
    }
    return values, {**values, **converted}


def merge(plan, models):
    mapping = {name: {int(pk): target for pk, target in records.items()}
               for name, records in plan["mapping"].items()}
    expected = {}
    for name in mapping:
        model = models[name]
        info = plan["local"]["models"][name]
        expected[name] = {}
        if name == "Pengurus":
            model._base_manager.filter(aktif=True, kepala_madrasah=True).update(kepala_madrasah=False)
        for source in info["rows"]:
            src_pk = source["id"]
            pk = mapping[name][src_pk]
            first = {**source, "atasan_id": None} if name == "JabatanOrganisasi" else source
            comparable, values = fields_for(model, first, info, mapping, plan["media"])
            if pk is None:
                if name == "Profil":
                    values["id"] = 1
                pk = model._base_manager.bulk_create([model(**values)])[0].pk
                mapping[name][src_pk] = pk
            elif model._base_manager.filter(pk=pk).update(**values) != 1:
                raise RuntimeError(f"Expected target disappeared: {name}#{pk}")
            expected[name][pk] = {"id": pk, **comparable}
        if name == "JabatanOrganisasi":
            for source in info["rows"]:
                pk = mapping[name][source["id"]]
                parent = source["atasan_id"]
                if parent is not None:
                    parent_pk = mapping[name][parent]
                    model._base_manager.filter(pk=pk).update(atasan_id=parent_pk)
                    expected[name][pk]["atasan_id"] = parent_pk
    return expected


def dashboard_test(admin):
    from rest_framework.test import APIRequestFactory, force_authenticate

    from website.models import Berita
    from website.views import KelolaBeritaViewSet

    with transaction.atomic():
        previous = Berita.objects.order_by("-pk").values_list("pk", flat=True).first() or 0
        request = APIRequestFactory().post("/api/kelola/berita/", {
            "judul": f"Uji sinkronisasi {uuid4().hex}",
            "ringkasan": "Uji internal pembuatan berita.",
            "isi": "Record sementara untuk menguji ID otomatis melalui dashboard.",
            "status": "draf",
        }, format="json")
        force_authenticate(request, user=admin)
        response = KelolaBeritaViewSet.as_view({"post": "create"})(request)
        if response.status_code != 201 or response.data["id"] <= previous:
            raise RuntimeError(f"Dashboard create check failed: HTTP {response.status_code}")
        if not response.data["slug"]:
            raise RuntimeError("Dashboard did not generate a slug.")
        transaction.set_rollback(True)
    return "Berita draft created through dashboard view and rolled back"


def load_snapshot_helpers(code):
    snapshot_module = {"__name__": "mimpk_snapshot"}
    exec(compile(code, "snapshot.py", "exec"), snapshot_module)
    return snapshot_module


def apply(bundle):
    helpers = load_snapshot_helpers(bundle.read("snapshot.py"))
    snapshot, encode = helpers["snapshot"], helpers["encode"]
    plan = json.loads(bundle.read("plan.json"))
    baseline = plan["target"]
    models = {model.__name__: model for model in apps.get_app_config("website").get_models()}
    if set(models) != set(plan["counts"]) or connection.vendor != "postgresql":
        raise RuntimeError("Expected the PostgreSQL website database.")
    with transaction.atomic(), connection.cursor() as cursor:
        cursor.execute("SET LOCAL lock_timeout = '8s'")
        cursor.execute("SELECT current_database(), current_user")
        if cursor.fetchone() != ("madrasah", "madrasah"):
            raise RuntimeError("Unexpected PostgreSQL database or user.")
        names = ", ".join(sorted(connection.ops.quote_name(m._meta.db_table) for m in models.values()))
        cursor.execute(f"LOCK TABLE {names} IN SHARE ROW EXCLUSIVE MODE")
        current = json.loads(json.dumps(snapshot(locked=True), default=encode))
        keys = ("auth_fingerprints", "admin", "models", "messages_fingerprint", "pending_migrations")
        if any(current[key] != baseline[key] for key in keys):
            raise RuntimeError("PostgreSQL changed after backup. Retry with a fresh backup.")
        admin = helpers["operational_admin"]()
        if not (admin and admin.is_active and admin.is_staff and admin.is_superuser):
            raise RuntimeError("An active staff superuser is required for the dashboard check.")
        media = install_media(bundle, plan)
        check_nginx(plan, media)
        automated = [model for name, model in models.items() if name not in {"Profil", "Pesan"}]
        for model in automated:
            sequence(cursor, model, repair=True)
        expected = merge(plan, models)
        cursor.execute("SET CONSTRAINTS ALL IMMEDIATE")
        dashboard = dashboard_test(admin)
        sequences = {model.__name__: sequence(cursor, model, repair=False) for model in automated}
        sequences["Pesan"] = sequence(cursor, models["Pesan"], repair=False)
        verified = json.loads(json.dumps(snapshot(locked=True), default=encode))
        for key in ("auth_fingerprints", "admin", "messages_fingerprint", "pending_migrations"):
            if verified[key] != baseline[key]:
                raise RuntimeError(f"Unexpected changes to {key}")
        for name, info in verified["models"].items():
            if info["count"] != plan["counts"][name]:
                raise RuntimeError(f"Unexpected row count: {name}")
            if name in expected and {row["id"]: row for row in info["rows"]} != expected[name]:
                raise RuntimeError(f"Content verification failed: {name}")
            if name not in expected and info.get("rows") != baseline["models"][name].get("rows"):
                raise RuntimeError(f"Held content changed: {name}")
    return {"verified": verified, "media": media, "dashboard_test": dashboard, "sequences_verified": sequences}


def verify_restart(verification):
    helpers = load_snapshot_helpers(verification["snapshot_script"])
    snapshot, encode = helpers["snapshot"], helpers["encode"]
    actual = json.loads(json.dumps(snapshot(), default=encode))
    for key in ("models", "admin", "auth_fingerprints", "messages_fingerprint", "pending_migrations"):
        if actual[key] != verification["expected"][key]:
            raise RuntimeError(f"Post-restart snapshot differs on {key}")
    media = {"nginx_files_verified": 0}
    check_nginx(verification["plan"], media)
    print(json.dumps(media))


if __name__ == "__main__":
    import shutil

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    django.setup()
    if "--verify" in sys.argv:
        verify_restart(json.load(sys.stdin))
    else:
        with TemporaryFile() as incoming:
            shutil.copyfileobj(sys.stdin.buffer, incoming)
            with ZipFile(incoming) as archive:
                print(json.dumps(apply(archive)))
