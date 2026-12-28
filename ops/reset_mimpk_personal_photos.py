"""Back up and clear the personal photo references on the local MIM PK Docker site."""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tarfile
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from time import monotonic, sleep
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import ProxyHandler, build_opener


PHOTO_FIELDS = {"Profil": "foto_ketua_prm", "Pengurus": "foto", "JabatanOrganisasi": "foto"}
POTRET_CMS_DIR = "potret-cms/"


def docker_action(action):
    import os

    import django

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    django.setup()
    from django.apps import apps
    from django.db import connection, transaction

    if connection.vendor != "postgresql":
        raise RuntimeError("Database aktif harus PostgreSQL.")
    models = {name: apps.get_model("website", name) for name in PHOTO_FIELDS}

    def referensi_lama(name, model):
        field = PHOTO_FIELDS[name]
        return model.objects.exclude(**{field: ""}).exclude(**{f"{field}__startswith": POTRET_CMS_DIR})

    def photos():
        return {name: list(referensi_lama(name, model).order_by("pk").values_list("pk", PHOTO_FIELDS[name]))
                for name, model in models.items()}

    with transaction.atomic(), connection.cursor() as cursor:
        cursor.execute("SELECT current_database(), current_user")
        if cursor.fetchone() != ("madrasah", "madrasah"):
            raise RuntimeError("Database aktif berbeda dari konfigurasi MIM PK Wirogunan.")
        if action == "clear":
            expected = json.load(sys.stdin)
            cursor.execute("SET LOCAL lock_timeout = '8s'")
            tables = ", ".join(sorted(connection.ops.quote_name(model._meta.db_table) for model in models.values()))
            cursor.execute(f"LOCK TABLE {tables} IN SHARE ROW EXCLUSIVE MODE")
            before = photos()
            if json.loads(json.dumps(before)) != expected:
                raise RuntimeError("Referensi foto berubah setelah backup. Buat cadangan ulang.")
            updated = {
                name: referensi_lama(name, model).update(**{PHOTO_FIELDS[name]: ""})
                for name, model in models.items()
            }
            if any(photos().values()):
                raise RuntimeError("Masih ada referensi foto personal.")
            result = {"cleared": updated}
        elif action == "snapshot":
            result = photos()
        else:
            raise RuntimeError("Perintah database tidak dikenal.")
    print(json.dumps(result), flush=True)


def file_hash(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def archive_static(root, backup):
    static = root / "frontend" / "public" / "guru"
    if not static.exists():
        return {}
    if static.resolve() != static or not static.is_dir():
        raise RuntimeError("Lokasi foto statis bukan direktori proyek yang diharapkan.")
    entries = sorted(static.iterdir())
    if not entries:
        static.rmdir()
        return {}
    if any(entry.is_symlink() or not entry.is_file()
           or (entry.suffix.lower() != ".jpg" and entry.name != "data-guru.json") for entry in entries):
        raise RuntimeError("Folder foto statis memiliki file yang perlu diperiksa.")
    destination = backup / "foto-statis"
    destination.mkdir()
    hashes = {}
    for entry in entries:
        copy = destination / entry.name
        shutil.copy2(entry, copy)
        hashes[entry.name] = file_hash(copy)
        if hashes[entry.name] != file_hash(entry):
            raise RuntimeError(f"Cadangan foto statis gagal diverifikasi: {entry.name}")
    (backup / "foto-statis-sha256.json").write_text(json.dumps(hashes, indent=2), encoding="utf-8")
    for entry in entries:
        if file_hash(entry) != hashes[entry.name]:
            raise RuntimeError(f"File berubah setelah backup: {entry.name}")
    for entry in entries:
        entry.unlink()
    static.rmdir()
    return hashes


def verify_frontend(opener, base):
    class Bundles(HTMLParser):
        def __init__(self):
            super().__init__()
            self.scripts = []
            self.styles = []

        def handle_starttag(self, tag, attrs):
            values = dict(attrs)
            if tag == "script" and values.get("type") == "module":
                self.scripts.append(values.get("src", ""))
            if tag == "link" and values.get("rel") == "stylesheet":
                self.styles.append(values.get("href", ""))

    def fetch(path):
        with opener.open(base + path, timeout=5) as response:
            return response.read().decode("utf-8")

    bundles = Bundles()
    bundles.feed(fetch("/profil/sambutan"))
    scripts = "".join(fetch(path) for path in bundles.scripts if path.startswith("/assets/"))
    styles = "".join(fetch(path) for path in bundles.styles if path.startswith("/assets/"))
    if ("Foto belum tersedia" not in scripts or "/media/potret-cms/" not in scripts
            or "/guru/" in scripts or "m-ibnu-haris.jpg" in scripts
            or ".personel-portrait{" not in styles):
        raise RuntimeError("localhost:3000 masih menyajikan bundle sebelum perbaikan potret.")
    try:
        with opener.open(base + "/guru/m-ibnu-haris.jpg", timeout=5):
            pass
    except HTTPError as error:
        if error.code == 404:
            return
        raise
    raise RuntimeError("URL foto statis lama masih tersedia.")


def reset_docker(backup):
    from audit_mimpk import COMPOSE, compose_exec, run

    for service in ("db", "backend", "frontend"):
        if not run([*COMPOSE, "ps", "--status", "running", "-q", service], capture_output=True).stdout.strip():
            raise RuntimeError(f"Layanan Docker belum berjalan: {service}")

    payload = Path(__file__).read_text(encoding="utf-8")

    def database(action, data=None):
        result = run(compose_exec("backend", "python", "-B", "-c", payload, "--container", action),
                     input=json.dumps(data).encode("utf-8"), capture_output=True)
        return json.loads(result.stdout)

    before = database("snapshot")
    (backup / "referensi-foto.json").write_text(json.dumps(before, indent=2), encoding="utf-8")
    dump = backup / "postgres.dump"
    with dump.open("wb") as output:
        run(compose_exec("db", "sh", "-ec",
                         'export PGPASSWORD="$POSTGRES_PASSWORD"; '
                         'exec pg_dump --no-password --format=custom --username="$POSTGRES_USER" "$POSTGRES_DB"'),
            stdout=output)
    with dump.open("rb") as data, (backup / "postgres-toc.txt").open("wb") as output:
        run(compose_exec("db", "pg_restore", "--list"), stdin=data, stdout=output)
    with dump.open("rb") as data:
        run(compose_exec("db", "pg_restore", "--exit-on-error", "--file=/dev/null"), stdin=data)

    archive = backup / "media-docker.tar"
    with archive.open("wb") as output:
        run(compose_exec("backend", "tar", "-C", "/srv/media", "-cf", "-", "."), stdout=output)
    files = {}
    with tarfile.open(archive, "r:") as media:
        for entry in media:
            if entry.isfile():
                with media.extractfile(entry) as data:
                    files[PurePosixPath(entry.name).as_posix()] = hashlib.file_digest(data, "sha256").hexdigest()
    missing = sorted({photo for rows in before.values() for _, photo in rows if photo not in files})
    manifest = {"postgres_sha256": file_hash(dump), "media_sha256": file_hash(archive),
                "media_files": files, "missing_before": missing}
    (backup / "backup-verified.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    run([*COMPOSE, "build", "backend", "frontend"])
    result = database("clear", before)
    result["verified_after_restart"] = False
    result_path = backup / "hasil.json"
    result_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    run([*COMPOSE, "up", "-d", "--no-deps", "--wait", "--wait-timeout", "90", "backend", "frontend"])
    if any(database("snapshot").values()):
        raise RuntimeError("Ada referensi foto yang kembali setelah startup.")

    opener = build_opener(ProxyHandler({}))
    base = "http://localhost:3000"
    deadline = monotonic() + 30
    while True:
        try:
            with opener.open(base + "/api/health/", timeout=3) as response:
                if response.status == 200:
                    break
        except OSError:
            if monotonic() >= deadline:
                raise
        if monotonic() >= deadline:
            raise RuntimeError("Healthcheck localhost:3000 belum berhasil.")
        sleep(1)
    for endpoint, field in (("/api/profil/", "foto_ketua_prm"),
                            ("/api/pengurus/?direktori=1", "foto"), ("/api/struktur/", "foto")):
        with opener.open(base + endpoint, timeout=5) as response:
            rows = json.load(response)
        rows = rows if isinstance(rows, list) else [rows]
        if any(row[field] and not urlsplit(row[field]).path.startswith("/media/" + POTRET_CMS_DIR) for row in rows):
            raise RuntimeError(f"Referensi foto lama masih disajikan: {endpoint}")
    run(compose_exec("frontend", "sh", "-ec", "test ! -e /usr/share/nginx/html/guru"))
    verify_frontend(opener, base)
    result["verified_after_restart"] = True
    result["localhost"] = base
    result_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result))


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--container":
        docker_action(sys.argv[2])
        return
    from audit_mimpk import ROOT

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backup-dir", required=True, type=Path, help="direktori cadangan di luar repository")
    parser.add_argument("--archive-static-only", action="store_true", help="cadangkan dan tarik foto statis dari frontend")
    args = parser.parse_args()
    parent = args.backup_dir.resolve()
    if parent.is_relative_to(ROOT.resolve()):
        parser.error("Lokasi cadangan harus berada di luar repository.")
    backup = parent / datetime.now().strftime("mimpk-foto-%Y%m%d-%H%M%S-%f")
    backup.mkdir(parents=True)
    print(f"Cadangan foto: {backup}", flush=True)
    assets = archive_static(ROOT.resolve(), backup)
    if assets:
        print(f"File foto statis dan daftar lama dicadangkan: {len(assets)}", flush=True)
    if not args.archive_static_only:
        try:
            reset_docker(backup)
        except subprocess.CalledProcessError as error:
            if error.stderr:
                sys.stderr.write(error.stderr.decode("utf-8", errors="replace"))
            raise SystemExit("Tahap Docker terhenti. Periksa keluaran dan folder cadangan.") from None


if __name__ == "__main__":
    main()
