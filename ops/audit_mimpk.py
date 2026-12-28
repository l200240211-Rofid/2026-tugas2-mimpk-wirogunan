"""Back up and compare MIM PK Wirogunan. This command does not write to Docker."""

import argparse
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import tarfile
from collections import Counter
from contextlib import closing
from datetime import datetime
from pathlib import Path, PurePosixPath
from urllib.parse import quote, urlsplit


ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / "backend"
COMPOSE = ["docker", "compose", "-p", "mimpk-wirogunan", "-f", str(ROOT / "compose.yaml")]
SNAPSHOT = Path(__file__).with_name("audit_mimpk_snapshot.py")
PUBLIC_FIELDS = {
    "Profil": ["selayang_foto"],
    "HeroSlide": ["file_publik"],
    "Prestasi": ["poster_publik"],
    "FotoGaleriFasilitas": ["file_publik"],
}
IDENTITY = {
    "Profil": [("id",)],
    "Pengurus": [("kode_data",), ("nama",)],
    "JabatanOrganisasi": [("nama", "urutan")],
    "HeroSlide": [("file_publik",), ("judul", "urutan")],
    "Layanan": [("slug",), ("nama",)],
    "Berita": [("slug",), ("judul",)],
    "Agenda": [("nama_kegiatan",)],
    "Tautan": [("url",), ("nama",)],
    "Prestasi": [("kode_data",), ("judul", "peserta", "kompetisi", "peringkat")],
    "Fasilitas": [("slug",), ("nama",)],
    "FotoGaleriFasilitas": [("slug",), ("file_publik",)],
}


def run(args, **kwargs):
    return subprocess.run(args, cwd=kwargs.pop("cwd", ROOT), check=True, **kwargs)


def save(folder, name, data):
    (folder / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha(file):
    return hashlib.file_digest(file, "sha256").hexdigest()


def file_sha(path):
    with path.open("rb") as file:
        return sha(file)


def tar_inventory(path):
    files = {}
    special = []
    with tarfile.open(path, "r:*") as archive:
        for member in archive:
            if member.isfile():
                name = str(PurePosixPath(member.name))
                if name in files:
                    raise ValueError(f"Duplicate archive member: {name}")
                with archive.extractfile(member) as file:
                    files[name] = {
                        "sha256": sha(file), "bytes": member.size, "mode": oct(member.mode),
                        "uid": member.uid, "gid": member.gid,
                    }
            elif not member.isdir():
                special.append({"path": member.name, "link": member.linkname})
    return files, special


def valid_path(name):
    return not (
        set(name) & {"\\", "?", "#", ":"}
        or any(part in ("", ".", "..") for part in name.split("/"))
    )


def references(snapshot, media, public):
    refs = {"media": [], "public": [], "url": []}
    for model, info in snapshot["models"].items():
        for row in info.get("rows", []):
            field_sets = {
                "media": info["file_fields"],
                "public": PUBLIC_FIELDS.get(model, []),
                "url": info["url_fields"],
            }
            for kind, fields in field_sets.items():
                for field in fields:
                    value = row[field]
                    if not value:
                        continue
                    item = {"model": model, "id": row["id"], "field": field, "value": value}
                    if kind == "url":
                        try:
                            url = urlsplit(value)
                            item["valid"] = bool(
                                url.scheme in ("http", "https") and url.hostname
                                and not re.search(r"\s", value)
                            )
                        except ValueError:
                            item["valid"] = False
                    else:
                        item["valid"] = valid_path(value)
                        inventory = media if kind == "media" else public
                        item["exists"] = value in inventory
                        item["url"] = ("/media/" if kind == "media" else "/") + quote(value)
                    refs[kind].append(item)
    return refs


def relations(snapshot):
    problems = []
    ids = {
        model: {row["id"] for row in info.get("rows", [])}
        for model, info in snapshot["models"].items()
    }
    for model, info in snapshot["models"].items():
        for row in info.get("rows", []):
            for field, target in info["foreign_keys"].items():
                if row[field] is not None and row[field] not in ids[target]:
                    problems.append([model, row["id"], field, row[field]])
    parents = {
        row["id"]: row["atasan_id"] for row in snapshot["models"]["JabatanOrganisasi"]["rows"]
    }
    for pk in parents:
        visited = set()
        parent = pk
        while parent in parents:
            if parent in visited:
                problems.append(["JabatanOrganisasi", pk, "cycle", parent])
                break
            visited.add(parent)
            parent = parents[parent]
    return problems


def backup_local(folder):
    source = (BACKEND / "db.sqlite3").as_uri() + "?mode=ro"
    database = folder / "sqlite.sqlite3"
    with closing(sqlite3.connect(source, uri=True)) as original, closing(sqlite3.connect(database)) as copy:
        original.backup(copy)
        if copy.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise RuntimeError("SQLite integrity_check failed")
        violations = copy.execute("PRAGMA foreign_key_check").fetchall()
    archive = folder / "media-local.tar"
    with tarfile.open(archive, "w", dereference=False) as output:
        output.add(BACKEND / "media", arcname=".")
    media, special = tar_inventory(archive)
    py = BACKEND / ".venv" / "Scripts" / "python.exe"
    # Python's -c mode includes the current directory on the import path.
    command = "import runpy,sys; sys.argv=[sys.argv[1],sys.argv[2]]; runpy.run_path(sys.argv[0],run_name='__main__')"
    result = run([str(py), "-c", command, str(SNAPSHOT), str(database)], cwd=BACKEND, capture_output=True)
    local = json.loads(result.stdout)
    public = {p.relative_to(ROOT / "frontend" / "public").as_posix()
              for p in (ROOT / "frontend" / "public").rglob("*") if p.is_file()}
    save(folder, "sqlite-content.json", local)
    save(folder, "audit-local.json", {
        "sqlite_integrity": "ok",
        "sqlite_fk_violations": violations,
        "relations": relations(local),
        "media": media,
        "media_special": special,
        "references": references(local, media, public),
    })
    return local, media


def compose_exec(service, *args, user=None, with_admin_config=False):
    command = [*COMPOSE, "exec", "-T"]
    if user:
        command.extend(("--user", user))
    if with_admin_config and (username := os.environ.get("MIMPK_ADMIN_USERNAME")):
        command.extend(("--env", f"MIMPK_ADMIN_USERNAME={username}"))
    return [*command, service, *args]


def backup_docker_files(folder, suffix="", *, media_user=None):
    database = folder / f"postgres{suffix}.dump"
    toc = folder / f"postgres-toc{suffix}.txt"
    archive = folder / f"media-docker{suffix}.tar"
    with database.open("wb") as file:
        run(compose_exec("db", "sh", "-ec",
                         'export PGPASSWORD="$POSTGRES_PASSWORD"; '
                         'exec pg_dump --no-password --format=custom --username="$POSTGRES_USER" "$POSTGRES_DB"'),
            stdout=file)
    with database.open("rb") as file, toc.open("wb") as output:
        run(compose_exec("db", "pg_restore", "--list"), stdin=file, stdout=output)
    with database.open("rb") as file:
        run(compose_exec("db", "pg_restore", "--exit-on-error", "--file=/dev/null"), stdin=file)
    with archive.open("wb") as file:
        run(compose_exec("backend", "tar", "-C", "/srv/media", "-cf", "-", ".", user=media_user), stdout=file)
    return database, toc, archive


def backup_docker(folder):
    for service in ("db", "backend", "frontend"):
        if not run([*COMPOSE, "ps", "--status", "running", "-q", service], capture_output=True).stdout.strip():
            raise RuntimeError(f"Project service is not running: {service}")
    _, _, archive = backup_docker_files(folder)
    media, special = tar_inventory(archive)
    with SNAPSHOT.open("rb") as script:
        result = run(compose_exec("backend", "python", "-B", "-", with_admin_config=True),
                     stdin=script, capture_output=True)
    target = json.loads(result.stdout)
    result = run(compose_exec("frontend", "sh", "-ec",
                              "cd /usr/share/nginx/html && find . -type f -print"), capture_output=True)
    public = {line.removeprefix("./") for line in result.stdout.decode("utf-8").splitlines()}
    result = run(compose_exec("frontend", "sh", "-ec",
                              "cd /srv/media && find . -type f -exec sh -c "
                              "'for f do if test -r \"$f\"; then printf \"%s\\n\" \"$f\"; fi; done' sh {} +",
                              user="nginx"), capture_output=True)
    nginx_readable = {line.removeprefix("./") for line in result.stdout.decode("utf-8").splitlines()}
    save(folder, "postgres-content.json", target)
    save(folder, "audit-docker.json", {
        "postgres_dump": "pg_restore --list and full decode passed",
        "media": media,
        "media_special": special,
        "media_unreadable_nginx": sorted(set(media) - nginx_readable),
        "permissions_backend": target["media"],
        "relations": relations(target),
        "references": references(target, media, public),
    })
    return target, media, public


def candidate_ids(row, source_rows, target_rows, keys):
    options = {}
    for fields in keys:
        value = tuple(row[field] for field in fields)
        if value[0] in (None, ""):
            continue
        targets = [item["id"] for item in target_rows if tuple(item[field] for field in fields) == value]
        if targets:
            options["+".join(fields)] = {
                "target_ids": targets,
                "source_count": sum(tuple(item[field] for field in fields) == value for item in source_rows),
            }
    return options


def compare(local, target):
    matches = {}
    details = {}
    for model, keys in IDENTITY.items():
        source_rows = local["models"][model]["rows"]
        target_rows = target["models"][model]["rows"]
        entries = []
        tentative = []
        for row in source_rows:
            options = candidate_ids(row, source_rows, target_rows, keys)
            candidates = {pk for match in options.values() for pk in match["target_ids"]}
            unique = len(candidates) == 1 and all(match["source_count"] == 1 for match in options.values())
            tentative.append(next(iter(candidates)) if unique else None)
            entries.append({"source_id": row["id"], "candidates": options})
        frequencies = Counter(tentative)
        matches[model] = {
            entry["source_id"]: pk for entry, pk in zip(entries, tentative)
            if pk is not None and frequencies[pk] == 1
        }
        details[model] = entries

    report = {}
    for model, entries in details.items():
        info = local["models"][model]
        targets = {row["id"]: row for row in target["models"][model]["rows"]}
        for entry, source in zip(entries, info["rows"]):
            pk = source["id"]
            selected = matches[model].get(pk)
            if pk in targets and pk != selected:
                entry["unmatched_target_at_same_pk"] = targets[pk]
            if selected is None:
                entry["status"] = "review" if entry["candidates"] else "source_only_candidate"
                entry["source"] = source
                continue
            entry["target_id"] = selected
            changes = {}
            for field, value in source.items():
                if field == "id":
                    continue
                target_value = targets[selected][field]
                related = info["foreign_keys"].get(field)
                equivalent = matches[related].get(value, "<unmapped FK>") if related and value is not None else value
                if equivalent != target_value:
                    changes[field] = {"sqlite": value, "postgres": target_value}
                    if related:
                        changes[field]["mapped_target_id"] = equivalent
            entry["status"] = "changed" if changes else "equal"
            entry["changes"] = changes
        report[model] = {
            "counts": [info["count"], len(targets)],
            "statuses": dict(Counter(entry["status"] for entry in entries)),
            "records": entries,
            "unmatched_targets": [row for pk, row in targets.items() if pk not in matches[model].values()],
        }
    report["Pesan"] = {
        "status": "held_for_approval",
        "counts": [local["models"]["Pesan"]["count"], target["models"]["Pesan"]["count"]],
        "classification": local["messages"],
    }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--docker", action="store_true", help="also back up and audit the existing Docker project")
    args = parser.parse_args()
    folder = ROOT / "backups" / ".env.sync-mimpk" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    folder.mkdir(parents=True, exist_ok=False)
    print(f"Audit directory: {folder}", flush=True)
    try:
        local, local_media = backup_local(folder)
        if args.docker:
            target, target_media, public = backup_docker(folder)
            save(folder, "comparison.json", compare(local, target))
            save(folder, "media-comparison.json", {
                "add_candidates": sorted(set(local_media) - set(target_media)),
                "same_content": sorted(p for p in local_media.keys() & target_media.keys()
                                       if local_media[p]["sha256"] == target_media[p]["sha256"]),
                "path_conflicts": sorted(p for p in local_media.keys() & target_media.keys()
                                         if local_media[p]["sha256"] != target_media[p]["sha256"]),
                "target_only": sorted(set(target_media) - set(local_media)),
                "desired_references": references(local, local_media, public),
            })
    finally:
        manifests = {p.name: {"bytes": p.stat().st_size, "sha256": file_sha(p)}
                     for p in sorted(folder.iterdir()) if p.is_file()}
        save(folder, "sha256.json", manifests)


if __name__ == "__main__":
    main()
