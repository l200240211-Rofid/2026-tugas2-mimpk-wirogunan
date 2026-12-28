"""Restore the reviewed Wirogunan catalogue and audit all website content."""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path, PurePosixPath
from tempfile import TemporaryFile
from time import monotonic, sleep
from urllib.parse import quote, urlsplit
from urllib.request import ProxyHandler, build_opener
from zipfile import ZIP_DEFLATED, ZipFile


CATALOG = {
    "ruang-kelas": ("ruang-kelas.png", "pembelajaran"),
    "gedung-putra": ("gedung-putra.png", "gedung"),
    "laboratorium-komputer": ("lab-komputer.png", "pembelajaran"),
    "masjid": ("masjid.png", "keagamaan"),
    "gedung-putri": ("gedung-putri.jpg", "gedung"),
    "aula-sekolah": ("aula.png", "kegiatan"),
}
ARCHIVED = ("perpustakaan", "ruang-uks")
OLD_SOURCE = "https://eprints.ums.ac.id/98423/1/naspub.pdf#page=8"
SCHOOL_PROFILE = "https://www.instagram.com/mimpkwirogunan/"
FIELDS = ("nama", "deskripsi", "deskripsi_katalog", "kategori", "urutan", "aktif", "tampil_beranda")


def source_catalog(local):
    rows = local["models"]["Fasilitas"]["rows"]
    ordered = sorted((row for row in rows if row["aktif"]), key=lambda row: (row["urutan"], row["id"]))
    if [row["slug"] for row in ordered] != list(CATALOG):
        raise RuntimeError("Katalog SQLite aktif berbeda dari susunan yang diminta.")
    for row in ordered:
        filename, category = CATALOG[row["slug"]]
        if row["gambar"] != "fasilitas/" + filename or row["kategori"] != category:
            raise RuntimeError(f"Gambar atau kategori SQLite berbeda untuk {row['slug']}.")
    return ordered


def media_plan(rows, local, current, public):
    from audit_mimpk import ROOT, file_sha

    files = {}
    for item in rows:
        name = item["gambar"]
        info = local[name]
        source_hash = info["sha256"]
        path = PurePosixPath(name)
        if file_sha(ROOT / "frontend" / "public" / path.name) != source_hash:
            raise RuntimeError(f"Gambar public dan backup SQLite berbeda untuk {name}.")
        destination = name
        if name in current and current[name]["sha256"] != source_hash:
            destination = str(path.with_name(f"{path.stem}-wirogunan-{source_hash[:16]}{path.suffix}"))
        present = current.get(destination)
        if present and present["sha256"] != source_hash:
            raise RuntimeError(f"Path media alternatif sudah dipakai: {destination}.")
        files[name] = {"destination": destination, "sha256": source_hash, "exists": present is not None}
    return {
        "media": files, "target_media": current,
        "excluded_media": {name: info["sha256"] for name, info in local.items() if name not in files},
        "references": {"media": [], "public": [
            {"url": "/" + PurePosixPath(name).name, "sha256": item["sha256"]}
            for name, item in files.items() if PurePosixPath(name).name in public
        ]},
    }


def restore_rows(model, rows, media):
    model.objects.filter(slug__in=ARCHIVED).update(aktif=False, tampil_beranda=False)
    for row in rows:
        current = model.objects.filter(slug=row["slug"]).first()
        values = {field: row[field] for field in FIELDS}
        values["gambar"] = media[row["gambar"]]["destination"]
        source = current.sumber if current else row["sumber"]
        values["sumber"] = source if source and source != OLD_SOURCE else SCHOOL_PROFILE
        if current:
            model.objects.filter(pk=current.pk).update(**values)
        else:
            model.objects.create(
                slug=row["slug"], jumlah=row["jumlah"], kapasitas=row["kapasitas"],
                kelengkapan=row["kelengkapan"], **values,
            )
        saved = model.objects.values(*values).get(slug=row["slug"])
        if saved != values:
            raise RuntimeError(f"Isi tersimpan berbeda untuk {row['slug']}.")


def container():
    import os

    import django

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    django.setup()
    from django.db import connection, transaction
    from website.models import Fasilitas

    if connection.vendor != "postgresql":
        raise RuntimeError("Pemulihan hanya untuk PostgreSQL Docker.")
    with TemporaryFile() as payload:
        shutil.copyfileobj(sys.stdin.buffer, payload)
        with ZipFile(payload) as bundle:
            helpers = {"__name__": "facility_media_helpers"}
            exec(compile(bundle.read("sync_helpers.py"), "sync_helpers.py", "exec"), helpers)
            plan = json.loads(bundle.read("plan.json"))
            with transaction.atomic(), connection.cursor() as cursor:
                cursor.execute("SET LOCAL lock_timeout = '8s'")
                cursor.execute("SELECT current_database(), current_user")
                if cursor.fetchone() != ("madrasah", "madrasah"):
                    raise RuntimeError("Identitas database tidak cocok.")
                cursor.execute("LOCK TABLE website_fasilitas IN SHARE ROW EXCLUSIVE MODE")
                if list(Fasilitas.objects.order_by("pk").values()) != plan["before"]:
                    raise RuntimeError("Fasilitas berubah setelah backup, ulangi dengan cadangan terbaru.")
                media = helpers["install_media"](bundle, plan)
                helpers["check_nginx"](plan, media)
                helpers["sequence"](cursor, Fasilitas, repair=True)
                restore_rows(Fasilitas, plan["rows"], plan["media"])
                next_id = helpers["sequence"](cursor, Fasilitas, repair=False)
                saved = list(Fasilitas.objects.order_by("pk").values())
    print(json.dumps({"rows": saved, "media": media, "next_id": next_id}))


def verify_localhost(rows, files):
    opener = build_opener(ProxyHandler({}))
    base = "http://localhost:3000"

    def get(path):
        return opener.open(base + path, timeout=5)

    deadline = monotonic() + 35
    while True:
        try:
            with get("/api/health/") as response:
                if response.status == 200:
                    break
        except OSError:
            pass
        if monotonic() >= deadline:
            raise RuntimeError("Healthcheck localhost:3000 tidak berhasil.")
        sleep(2)
    for endpoint, expected in (("/api/fasilitas/", rows),
                               ("/api/fasilitas/?beranda=1", [row for row in rows if row["tampil_beranda"]])):
        with get(endpoint) as response:
            actual = json.load(response)
        if [row["slug"] for row in actual] != [row["slug"] for row in expected]:
            raise RuntimeError(f"Urutan fasilitas berbeda di localhost:3000{endpoint}.")
        for actual_row, source in zip(actual, expected, strict=True):
            if any(actual_row[field] != source[field] for field in FIELDS if field not in {"aktif", "tampil_beranda"}):
                raise RuntimeError(f"Isi API publik berbeda untuk {source['slug']}.")
            location = "/media/" + quote(files[source["gambar"]]["destination"])
            if urlsplit(actual_row["gambar"] or "").path != location:
                raise RuntimeError(f"URL media berbeda untuk {source['slug']}.")
            with get(location) as image:
                if (not image.headers.get_content_type().startswith("image/")
                        or hashlib.file_digest(image, "sha256").hexdigest() != files[source["gambar"]]["sha256"]):
                    raise RuntimeError(f"Gambar tidak valid di localhost:3000{location}.")
    for route in ("/", "/fasilitas", "/api/galeri-fasilitas/"):
        with get(route) as response:
            if response.status != 200:
                raise RuntimeError(f"Halaman atau galeri tidak tersedia: {route}.")


def apply(folder, local, target, local_media, target_media, public, rows):
    from audit_mimpk import COMPOSE, SNAPSHOT, compare, compose_exec, file_sha, run, save

    allowed_migration = "website.0022_katalog_fasilitas_wirogunan"
    if set(target["pending_migrations"]) - {allowed_migration}:
        raise RuntimeError("Ada migrasi Docker lain yang tertunda. Periksa audit sebelum pemulihan fasilitas.")
    if local["models"]["Fasilitas"]["fields"] != target["models"]["Fasilitas"]["fields"]:
        raise RuntimeError("Skema Fasilitas SQLite dan PostgreSQL berbeda.")
    allowed = set(CATALOG) | set(ARCHIVED)
    before = target["models"]["Fasilitas"]["rows"]
    if any(row["aktif"] and row["slug"] not in allowed for row in before):
        raise RuntimeError("Terdapat fasilitas aktif lain. Periksa comparison.json sebelum mengubah katalog.")
    for name in ("audit-local.json", "audit-docker.json"):
        audit = json.loads((folder / name).read_text(encoding="utf-8"))
        if audit["media_special"] or audit.get("sqlite_fk_violations"):
            raise RuntimeError(f"Arsip atau relasi tidak lolos validasi: {name}.")
    plan = media_plan(rows, local_media, target_media, public)
    plan.update({"before": before, "rows": rows})
    save(folder, "rencana-fasilitas.json", plan)
    backup_names = ("sqlite.sqlite3", "media-local.tar", "postgres.dump", "postgres-toc.txt", "media-docker.tar")
    save(folder, "backup-verified.json", {name: file_sha(folder / name) for name in backup_names})
    run([*COMPOSE, "build", "backend", "frontend"])
    bundle_path = folder / "fasilitas.zip"
    with ZipFile(bundle_path, "w", compression=ZIP_DEFLATED) as bundle:
        bundle.writestr("plan.json", json.dumps(plan))
        bundle.write(Path(__file__).with_name("sync_mimpk_container.py"), "sync_helpers.py")
        bundle.write(folder / "media-local.tar", "media.tar")
    script = Path(__file__).read_text(encoding="utf-8")
    with bundle_path.open("rb") as payload, (folder / "hasil-fasilitas.json").open("wb") as output:
        run(compose_exec("backend", "python", "-B", "-c", script, "--container"), stdin=payload, stdout=output)
    run([*COMPOSE, "up", "-d", "--no-deps", "--force-recreate", "--wait", "--wait-timeout", "90", "backend", "frontend"])
    verify_localhost(rows, plan["media"])
    with SNAPSHOT.open("rb") as program:
        after = json.loads(run(compose_exec("backend", "python", "-B", "-", with_admin_config=True),
                               stdin=program, capture_output=True).stdout)
    outcome = json.loads((folder / "hasil-fasilitas.json").read_text(encoding="utf-8"))
    if outcome["rows"] != after["models"]["Fasilitas"]["rows"]:
        raise RuntimeError("Isi fasilitas berubah setelah startup Django.")
    for name, previous in target["models"].items():
        if name != "Fasilitas" and ((previous["count"], previous.get("rows")) !=
                                  (after["models"][name]["count"], after["models"][name].get("rows"))):
            raise RuntimeError(f"Isi model di luar ruang lingkup berbeda setelah restart: {name}.")
    for key in ("auth_fingerprints", "admin", "messages_fingerprint"):
        if target[key] != after[key]:
            raise RuntimeError(f"Isi di luar katalog berbeda setelah restart: {key}.")
    save(folder, "audit-setelah.json", compare(local, after))
    save(folder, "report.json", {
        "counts_before": {name: model["count"] for name, model in target["models"].items()},
        "counts_after": {name: model["count"] for name, model in after["models"].items()},
        "active_facilities": [row["slug"] for row in rows],
        "media": outcome["media"], "next_id": outcome["next_id"], "localhost_verified": True,
    })


def main():
    if sys.argv[1:] == ["--container"]:
        container()
        return
    from audit_mimpk import ROOT, backup_docker, backup_local, compare, file_sha, save

    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--apply", action="store_true")
    modes.add_argument("--reference", type=Path, help="snapshot simulasi untuk audit per kolom")
    args = parser.parse_args()
    folder = ROOT / "backups" / ".env.sync-mimpk" / datetime.now().strftime("fasilitas-%Y%m%d-%H%M%S-%f")
    folder.mkdir(parents=True)
    print(f"Backup dan audit: {folder}", flush=True)
    try:
        local, media = backup_local(folder)
        rows = source_catalog(local)
        staged = media_plan(rows, media, {}, set())
        save(folder, "katalog-sqlite.json", {"rows": rows, "media": staged["media"]})
        if args.reference:
            target = json.loads(args.reference.read_text(encoding="utf-8"))
            save(folder, "comparison.json", {"basis": "simulasi", "models": compare(local, target)})
        elif args.apply:
            target, target_media, public = backup_docker(folder)
            save(folder, "comparison.json", {"basis": "PostgreSQL Docker", "models": compare(local, target)})
            apply(folder, local, target, media, target_media, public, rows)
    except subprocess.CalledProcessError as error:
        if error.stderr:
            sys.stderr.write(error.stderr.decode("utf-8", errors="replace"))
        raise SystemExit(f"Tahap Docker gagal. Periksa {folder}.") from None
    finally:
        save(folder, "sha256.json", {
            path.name: {"bytes": path.stat().st_size, "sha256": file_sha(path)}
            for path in folder.iterdir() if path.is_file() and path.name != "sha256.json"
        })


if __name__ == "__main__":
    main()
