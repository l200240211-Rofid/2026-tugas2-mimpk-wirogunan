"""Audit or apply the reviewed content synchronization for MIM PK Wirogunan."""

import argparse
import json
import re
import subprocess
import sys
from copy import deepcopy
from datetime import datetime
from pathlib import Path, PurePosixPath
from time import monotonic, sleep
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo
from zipfile import ZIP_DEFLATED, ZipFile

from audit_mimpk import (
    COMPOSE, IDENTITY, ROOT, SNAPSHOT, backup_docker, backup_local, compare, compose_exec,
    file_sha, references, relations, run, save, valid_path,
)


LEGACY_AGENDA = {
    ("Kunjungan SD Muhammadiyah 12 Semarang", "2025-05-14"),
    ("Penilaian Dekorasi Ruang Kelas", "2024-09-02"),
    ("Pelatihan Kepenulisan Soal", "2024-02-24"),
}
HEAD_CODE = "wirogunan-m-ibnu-haris-spd"
LEGACY_SOURCE = "https://eprints.ums.ac.id/98423/1/naspub.pdf#page=8"
LEGACY_MISSION = (
    "Memperkuat pemahaman dan pengamalan Islam. Menyelenggarakan pembelajaran kreatif dan efektif. "
    "Mengembangkan kreativitas dan kemampuan siswa. Menyelenggarakan pendidikan yang komprehensif. "
    "Membentuk karakter Islami. Menumbuhkan kepedulian terhadap lingkungan."
)
LEGACY_SIGNALS = re.compile(r"al[\s-]*kautsar|gumpang|heru nugroho|eprints\.ums\.ac\.id/98423", re.I)
HOLD_MEDIA = ("profil/sekolah.png", "berita/Juara_Futsal_Putra.jpg")


def agenda_date(row):
    if row["waktu_mulai"]:
        return datetime.fromisoformat(row["waktu_mulai"]).astimezone(ZoneInfo("Asia/Jakarta")).date().isoformat()
    return row["tanggal"]


def legacy_reason(model, row):
    if model == "Pengurus" and re.findall(r"[a-z]+", row["nama"].casefold())[:2] == ["heru", "nugroho"]:
        return "personel SDIT Al-Kautsar"
    if model == "Agenda" and (row["nama_kegiatan"], agenda_date(row)) in LEGACY_AGENDA:
        return "agenda SDIT Al-Kautsar dari migrasi 0007"
    if model == "Prestasi" and urlsplit(row["sumber"]).hostname == "sditmuhalkautsar.sch.id":
        return "sumber SDIT Al-Kautsar"
    return None


def review_source(source):
    eligible = deepcopy(source)
    excluded, held, signals = {}, {}, {}
    for model, info in eligible["models"].items():
        for row in info.get("rows", []):
            findings = [field for field, value in row.items()
                        if isinstance(value, str) and LEGACY_SIGNALS.search(value)]
            if findings:
                signals.setdefault(model, {})[row["id"]] = findings
            reason = legacy_reason(model, row)
            if reason:
                excluded.setdefault(model, {})[row["id"]] = reason
                continue
            fields = {}
            if model == "Profil":
                if " ".join(row["misi"].split()) == LEGACY_MISSION:
                    fields["misi"] = "teks sama dengan seed SDIT Al-Kautsar"
                if row["gambar_utama"] == HOLD_MEDIA[0]:
                    fields["gambar_utama"] = "foto gedung SDIT Al-Kautsar"
            if model == "Layanan" and row["slug"] == "english-club":
                if row["ringkasan"] == "Pengembangan kemampuan bahasa Inggris.":
                    fields["ringkasan"] = "redaksi identik dengan seed lama untuk program yang masih relevan"
                if row["deskripsi"] == "Ekstrakurikuler pilihan yang mendukung kemampuan berbahasa Inggris siswa.":
                    fields["deskripsi"] = "redaksi identik dengan seed lama untuk program yang masih relevan"
            if model == "Fasilitas" and row["sumber"] == LEGACY_SOURCE:
                fields["sumber"] = "publikasi meneliti SDIT Al-Kautsar"
            if fields:
                held.setdefault(model, {})[row["id"]] = fields
        if model in excluded:
            info["rows"] = [row for row in info["rows"] if row["id"] not in excluded[model]]
            info["count"] = len(info["rows"])
    people = eligible["models"]["Pengurus"]["rows"]
    head = [row for row in people if row["aktif"] and row["kepala_madrasah"]]
    roles = eligible["models"]["JabatanOrganisasi"]["rows"]
    if (len(head) != 1 or head[0]["kode_data"] != HEAD_CODE or not head[0]["pimpinan"]
            or not any(role["nama"] == "KEPALA MADRASAH" and role["pengurus_id"] == head[0]["id"]
                       for role in roles)):
        raise RuntimeError("Identitas atau FK kepala aktif tidak cocok dengan MIM PK Wirogunan.")
    if relations(eligible):
        raise RuntimeError("Ada relasi yang masih merujuk record di luar ruang lingkup.")
    return eligible, {"excluded": excluded, "held_fields": held, "legacy_signals": signals,
                      "held_media": list(HOLD_MEDIA), "head_code": HEAD_CODE}


def build_plan(eligible, target, scope, local_media, target_media, public):
    models = eligible["models"]
    if (eligible["pending_migrations"] or target["pending_migrations"]
            or set(models) != set(IDENTITY) | {"Pesan"} or set(models) != set(target["models"])
            or relations(target)):
        raise RuntimeError("Periksa migrasi, skema dan relasi PostgreSQL sebelum impor.")
    if not all(target["admin"].get(key) for key in ("present", "is_active", "is_staff", "is_superuser")):
        raise RuntimeError("Administrator operasional harus superuser staf yang aktif. "
                           "Atur MIMPK_ADMIN_USERNAME jika akun belum bisa dipilih secara unik.")
    people = target["models"]["Pengurus"]
    heads = [row for row in people["rows"] if row["aktif"] and row["kepala_madrasah"]]
    if models["Pengurus"]["count"] != 22 or people["count"] != 22 or [r["kode_data"] for r in heads] != [HEAD_CODE]:
        raise RuntimeError("Daftar 22 pengurus atau kepala aktif PostgreSQL perlu ditinjau.")

    # These facility records cite the legacy school. Preserve the target catalog until its sources are verified.
    plan_source = deepcopy(eligible)
    counts = {name: info["count"] for name, info in models.items()}
    counts.update({name: target["models"][name]["count"] for name in ("Fasilitas", "Pesan")})
    diff = compare(eligible, target)
    mapping = {}
    blocked_hashes = {local_media[file]["sha256"] for file in HOLD_MEDIA if file in local_media}
    for name in IDENTITY:
        if name == "Fasilitas":
            continue
        source, destination = models[name], target["models"][name]
        if (source["fields"] != destination["fields"] or source["foreign_keys"] != destination["foreign_keys"]
                or source["validation"]):
            raise RuntimeError(f"Skema atau validasi berbeda pada {name}.")
        entries = diff[name]
        if entries["unmatched_targets"] or entries["statuses"].get("review"):
            raise RuntimeError(f"Ada record {name} yang belum bisa dipasangkan. Lihat comparison.json.")
        mapping[name] = {entry["source_id"]: entry.get("target_id") for entry in entries["records"]}
        target_rows = {row["id"]: row for row in destination["rows"]}
        for row in plan_source["models"][name]["rows"]:
            held = scope["held_fields"].get(name, {}).get(row["id"], {})
            flags = set(scope["legacy_signals"].get(name, {}).get(row["id"], []))
            if flags - set(held):
                raise RuntimeError(f"Indikasi sisa Al-Kautsar perlu ditinjau pada {name}#{row['id']}.")
            current = target_rows.get(mapping[name][row["id"]], {})
            if name in {"Pengurus", "Prestasi"} and current and row["kode_data"] != current["kode_data"]:
                raise RuntimeError(f"Kode identitas berbeda pada {name}#{row['id']}.")
            for field in held:
                value = current.get(field, "")
                if name == "Profil" and field == "misi" and (
                        " ".join(value.split()) == LEGACY_MISSION or LEGACY_SIGNALS.search(value)):
                    value = ""
                if name == "Profil" and field == "gambar_utama":
                    previous = target_media.get(value, {}).get("sha256")
                    if value in HOLD_MEDIA or previous in blocked_hashes:
                        value = ""
                row[field] = value

    media = {}
    excluded_media = {}
    for name, details in local_media.items():
        if not valid_path(name):
            raise RuntimeError(f"Path media tidak aman: {name}")
        hash_value = details["sha256"]
        if name in HOLD_MEDIA or hash_value in blocked_hashes:
            excluded_media[name] = hash_value
            continue
        destination = name
        if name in target_media and target_media[name]["sha256"] != hash_value:
            path = PurePosixPath(name)
            destination = str(path.with_name(f"{path.stem}-sqlite-{hash_value[:16]}{path.suffix}"))
        existing = target_media.get(destination)
        if existing and existing["sha256"] != hash_value:
            raise RuntimeError(f"Path media alternatif sudah dipakai: {destination}")
        media[name] = {"destination": destination, "sha256": hash_value, "exists": existing is not None}
    if len({entry["destination"] for entry in media.values()}) != len(media):
        raise RuntimeError("Lebih dari satu file mengarah ke path tujuan yang sama.")
    for name in mapping:
        for row in plan_source["models"][name]["rows"]:
            for field in models[name]["file_fields"]:
                value = row[field]
                if value and value not in media:
                    copied_from_source = next((original for original, entry in media.items()
                                               if entry["destination"] == value), None)
                    if not copied_from_source and value not in target_media:
                        raise RuntimeError(f"File tidak tersedia untuk {name}#{row['id']}.{field}: {value}")
    scoped_refs = deepcopy(plan_source)
    scoped_refs["models"]["Fasilitas"] = target["models"]["Fasilitas"]
    refs = references(scoped_refs, set(media) | set(target_media), public)
    if any(not ref["valid"] or not ref.get("exists", True)
           for items in refs.values() for ref in items):
        raise RuntimeError("Referensi media, aset, atau URL belum valid.")
    fallback = "gedung-profil.png"
    if fallback not in public:
        raise RuntimeError("Aset fallback Profil belum tersedia di Nginx.")
    refs["public"].append({"url": "/" + fallback,
                           "sha256": file_sha(ROOT / "frontend" / "public" / fallback)})
    return {
        "local": plan_source, "target": target, "mapping": mapping, "counts": counts,
        "media": media, "excluded_media": excluded_media,
        "target_media": target_media, "references": refs,
    }


def apply_plan(folder, plan):
    for name in ("audit-local.json", "audit-docker.json"):
        audit = json.loads((folder / name).read_text(encoding="utf-8"))
        if audit["media_special"] or audit.get("sqlite_fk_violations"):
            raise RuntimeError(f"Backup memuat file khusus atau FK yang tidak valid: {name}")
    backup_names = ("sqlite.sqlite3", "media-local.tar", "postgres.dump", "postgres-toc.txt", "media-docker.tar")
    save(folder, "backup-verified.json", {name: file_sha(folder / name) for name in backup_names})
    bundle = folder / "payload.zip"
    with ZipFile(bundle, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr("plan.json", json.dumps(plan))
        archive.write(SNAPSHOT, "snapshot.py")
        archive.write(folder / "media-local.tar", "media.tar")
    script = Path(__file__).with_name("sync_mimpk_container.py").read_text(encoding="utf-8")
    with bundle.open("rb") as payload, (folder / "result.json").open("wb") as output:
        run(compose_exec("backend", "python", "-B", "-c", script, with_admin_config=True),
            stdin=payload, stdout=output)
    outcome = json.loads((folder / "result.json").read_text(encoding="utf-8"))
    summary = {
        "counts_before": {name: info["count"] for name, info in plan["target"]["models"].items()},
        "counts_after": {name: info["count"] for name, info in outcome["verified"]["models"].items()},
        "operational_admin": outcome["verified"]["admin"],
        "auth_unchanged": outcome["verified"]["auth_fingerprints"] == plan["target"]["auth_fingerprints"],
        "media": outcome["media"],
        "dashboard": outcome["dashboard_test"],
        "sequences": outcome["sequences_verified"],
        "preserved_models": ["Fasilitas", "Pesan"],
        "excluded_media": sorted(plan["excluded_media"]),
        "restart_verified": False,
    }
    save(folder, "report.json", summary)
    print("Transaksi selesai. Memeriksa layanan setelah restart backend dan frontend.", flush=True)
    run([*COMPOSE, "restart", "backend", "frontend"])
    deadline = monotonic() + 75
    health = ("from urllib.request import urlopen; "
              "assert urlopen('http://localhost:8000/api/health/',timeout=3).status==200; "
              "assert urlopen('http://frontend/api/health/',timeout=3).status==200")
    while True:
        try:
            run(compose_exec("backend", "python", "-B", "-c", health), capture_output=True, timeout=6)
            break
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            if monotonic() >= deadline:
                raise RuntimeError("Commit selesai, tetapi healthcheck setelah restart belum lulus.")
            sleep(2)
    verification = {"expected": outcome["verified"], "plan": plan,
                    "snapshot_script": SNAPSHOT.read_text(encoding="utf-8")}
    run(compose_exec("backend", "python", "-B", "-c", script, "--verify", with_admin_config=True),
        input=json.dumps(verification).encode("utf-8"))
    summary["restart_verified"] = True
    save(folder, "report.json", summary)
    print(json.dumps(summary, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--docker", action="store_true", help="cadangkan dan bandingkan PostgreSQL aktual")
    modes.add_argument("--reference", type=Path, help="bandingkan snapshot acuan, beri label sebagai simulasi")
    modes.add_argument("--apply", action="store_true", help="buat backup, impor konten yang lolos audit, dan verifikasi")
    args = parser.parse_args()
    folder = ROOT / "backups" / ".env.sync-mimpk" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    folder.mkdir(parents=True)
    print(f"Backup dan audit: {folder}", flush=True)
    try:
        source, local_media = backup_local(folder)
        eligible, scope = review_source(source)
        save(folder, "scope.json", scope)
        if args.reference:
            target = json.loads(args.reference.read_text(encoding="utf-8"))
            basis = "snapshot acuan, bukan keadaan PostgreSQL aktual"
        elif args.docker or args.apply:
            target, target_media, public = backup_docker(folder)
            basis = "snapshot PostgreSQL Docker"
        else:
            return
        report = compare(eligible, target)
        save(folder, "comparison.json", {"basis": basis, "scope": scope, "models": report})
        for model, info in report.items():
            print(model, info["counts"], info.get("statuses", info.get("status")))
        if args.apply:
            plan = build_plan(eligible, target, scope, local_media, target_media, public)
            apply_plan(folder, plan)
    except subprocess.CalledProcessError as error:
        if error.stderr:
            sys.stderr.write(error.stderr.decode("utf-8", errors="replace"))
        raise SystemExit(f"Proses Docker terhenti. Periksa {folder}.") from None
    finally:
        save(folder, "sha256.json", {
            path.name: {"bytes": path.stat().st_size, "sha256": file_sha(path)}
            for path in folder.iterdir() if path.is_file()
        })


if __name__ == "__main__":
    main()
