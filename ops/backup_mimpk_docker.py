"""Create a verified PostgreSQL and media backup for the running MIM PK project."""

import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from audit_mimpk import COMPOSE, ROOT, backup_docker_files, file_sha, run, save, tar_inventory


def running_volume(service, destination):
    container_ids = run([*COMPOSE, "ps", "--status", "running", "-q", service],
                        capture_output=True, text=True).stdout.split()
    if len(container_ids) != 1:
        raise RuntimeError(f"Diharapkan satu container {service} aktif dalam proyek mimpk-wirogunan.")
    mounts = json.loads(run(
        ["docker", "inspect", "--type", "container", "--format", "{{json .Mounts}}", container_ids[0]],
        capture_output=True,
    ).stdout)
    for mount in mounts:
        if mount["Type"] == "volume" and mount["Destination"] == destination and mount.get("Name"):
            return mount["Name"]
    raise RuntimeError(f"Volume Docker tidak ditemukan pada {service}:{destination}.")


def tar_contents(path):
    size = path.stat().st_size
    if size < 1024 or size % 512:
        raise RuntimeError("Ukuran arsip media tidak sesuai format tar.")
    with path.open("rb") as archive:
        archive.seek(-1024, 2)
        if archive.read() != bytes(1024):
            raise RuntimeError("Penanda akhir arsip media tidak lengkap.")
    files, special = tar_inventory(path)
    return {"files": len(files), "file_bytes": sum(entry["bytes"] for entry in files.values()),
            "special_entries": len(special)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backup-dir", required=True, type=Path,
                        help="direktori privat di luar repositori Git")
    args = parser.parse_args()
    parent = args.backup_dir.resolve()
    if parent.is_relative_to(ROOT) or any((path / ".git").exists() for path in (parent, *parent.parents)):
        parser.error("Direktori backup harus berada di luar repositori Git.")

    folder = None
    try:
        volumes = {"postgresql": running_volume("db", "/var/lib/postgresql/data"),
                   "media": running_volume("backend", "/srv/media")}
        started = datetime.now().astimezone()
        stamp = started.strftime("%Y%m%d-%H%M%S-%f")
        folder = parent / f"mimpk-wirogunan-{stamp}"
        folder.mkdir(mode=0o700, parents=True)
        print(f"Backup: {folder}", flush=True)
        database, toc, media = backup_docker_files(folder, suffix=f"-{stamp}", media_user="0:0")
        with database.open("rb") as dump:
            if dump.read(5) != b"PGDMP":
                raise RuntimeError("Hasil pg_dump tidak berformat PostgreSQL custom.")
        media_contents = tar_contents(media)
        result = {
            "project": "mimpk-wirogunan",
            "started_at": started.isoformat(),
            "verified_at": datetime.now().astimezone().isoformat(),
            "folder": str(folder),
            "volumes": volumes,
            "verification": {"postgresql": "pg_restore --list dan pembacaan penuh lulus",
                             "media": "arsip dan seluruh file reguler terbaca", **media_contents},
            "artifacts": {
                path.name: {"bytes": path.stat().st_size, "sha256": file_sha(path)}
                for path in (database, toc, media)
            },
        }
        save(folder, f"verifikasi-{stamp}.json", result)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (subprocess.CalledProcessError, OSError, RuntimeError, ValueError) as error:
        detail = error.stderr if isinstance(error, subprocess.CalledProcessError) else str(error)
        if isinstance(detail, bytes):
            detail = detail.decode("utf-8", errors="replace")
        if detail:
            print(detail.strip(), file=sys.stderr)
        status = f" Folder belum lengkap: {folder}" if folder else " Folder backup belum dibuat."
        raise SystemExit("Backup Docker tidak selesai." + status) from None


if __name__ == "__main__":
    main()
