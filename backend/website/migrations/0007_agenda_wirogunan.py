from datetime import date, datetime
from zoneinfo import ZoneInfo

from django.db import migrations


AGENDA_ALKAUTSAR = (
    ("Kunjungan SD Muhammadiyah 12 Semarang", date(2025, 5, 14)),
    ("Penilaian Dekorasi Ruang Kelas", date(2024, 9, 2)),
    ("Pelatihan Kepenulisan Soal", date(2024, 2, 24)),
)

AGENDA_WIROGUNAN = (
    {
        "nama_kegiatan": "SPMB Tahun Ajaran 2027/2028",
        "kategori": "penerimaan",
        "status": "berlangsung",
        "prioritas_beranda": 1,
        "ringkasan": "Penerimaan murid baru MIM PK Wirogunan tahun ajaran 2027/2028.",
        "keterangan": (
            "Sistem Penerimaan Murid Baru MIM PK Wirogunan tahun ajaran 2027/2028. "
            "Hingga akhir November 2026, tercatat 49 siswa telah diterima."
        ),
    },
    {
        "nama_kegiatan": "Market Day",
        "tanggal": date(2027, 1, 28),
        "kategori": "kegiatan_siswa",
        "status": "terjadwal",
        "prioritas_beranda": 2,
        "ringkasan": "Pembelajaran kewirausahaan bagi peserta didik.",
        "keterangan": (
            "Kegiatan pembelajaran kewirausahaan yang melatih kreativitas, "
            "kemandirian, dan keterampilan jual beli peserta didik."
        ),
    },
    {
        "nama_kegiatan": "Pesantren Kilat Ramadan",
        "periode": "Ramadan",
        "kategori": "keagamaan",
        "status": "tentatif",
        "prioritas_beranda": 3,
        "ringkasan": "Pembinaan keagamaan selama Ramadan.",
        "keterangan": (
            "Kegiatan pembinaan keagamaan selama Ramadan yang dilaksanakan "
            "mulai pagi hingga berbuka puasa bersama."
        ),
    },
    {
        "nama_kegiatan": "ASAT (Asesmen Sumatif Akhir Tahun)",
        "periode": "Akhir Mei",
        "kategori": "akademik",
        "status": "tentatif",
        "ringkasan": "Evaluasi pembelajaran akhir tahun ajaran.",
        "keterangan": "Kegiatan evaluasi pembelajaran peserta didik pada akhir tahun ajaran.",
    },
    {
        "nama_kegiatan": "ASAS (Asesmen Sumatif Akhir Semester)",
        "periode": "Desember",
        "kategori": "akademik",
        "status": "tentatif",
        "ringkasan": "Evaluasi pembelajaran akhir semester.",
        "keterangan": "Kegiatan evaluasi pembelajaran peserta didik pada akhir semester.",
    },
    {
        "nama_kegiatan": "Qur'an Camp",
        "periode": "Tanggal belum ditentukan",
        "kategori": "keagamaan",
        "status": "tentatif",
        "ringkasan": "Bagian dari rangkaian program tahfidz madrasah.",
        "keterangan": (
            "Bagian dari rangkaian program tahfidz setelah peserta didik "
            "menyelesaikan tahap halaqah dan Juz'iyah."
        ),
    },
    {
        "nama_kegiatan": "Wisuda Tahfidz Al-Qur'an Juz 29 dan 30",
        "periode": "Semester 1",
        "kategori": "keagamaan",
        "status": "tentatif",
        "ringkasan": "Apresiasi atas pencapaian hafalan Al-Qur'an peserta didik.",
        "keterangan": (
            "Kegiatan apresiasi atas pencapaian hafalan Al-Qur'an peserta didik. "
            "Pada tahun 2026, wisuda tahfidz diikuti 74 peserta, "
            "menjadi rekor jumlah peserta terbanyak madrasah."
        ),
    },
)


def isi_agenda(apps, schema_editor):
    agenda = apps.get_model("website", "Agenda").objects.using(schema_editor.connection.alias)
    zona_waktu = ZoneInfo("Asia/Jakarta")
    for nama, tanggal in AGENDA_ALKAUTSAR:
        waktu_mulai = datetime(tanggal.year, tanggal.month, tanggal.day, tzinfo=zona_waktu)
        agenda.filter(nama_kegiatan=nama, waktu_mulai=waktu_mulai).update(diarsipkan=True)

    for data in AGENDA_WIROGUNAN:
        if not agenda.filter(nama_kegiatan=data["nama_kegiatan"]).exists():
            agenda.create(**data)


class Migration(migrations.Migration):
    dependencies = [("website", "0006_agenda_schedule")]

    operations = [migrations.RunPython(isi_agenda)]
