from django.db import migrations


KONTEN = (
    ("tahfidz-al-quran", "Tahfidz Al-Qur'an Juz 29 dan 30",
     "Membentuk generasi Qur'ani melalui pembelajaran, hafalan, dan penguatan nilai-nilai Al-Qur'an secara bertahap."),
    ("quran-camp", "Qur'an Camp",
     "Kegiatan pembinaan hafalan dan karakter peserta didik melalui pengalaman belajar bersama."),
    ("islamic-full-day-school", "Islamic Full Day School",
     "Pembelajaran sehari penuh dengan mengintegrasikan pendidikan akademik dan nilai-nilai Islam."),
    ("hafalan-hadis-arbain", "Hafalan Hadis Arba'in",
     "Mengenal, menghafal, dan membiasakan nilai-nilai hadis dalam kehidupan sehari-hari."),
    ("sekolah-ramah-anak", "Sekolah Ramah Anak",
     "Menciptakan lingkungan pendidikan yang aman, nyaman, dan mendukung tumbuh kembang anak."),
    ("sekolah-sehat", "Sekolah Sehat",
     "Menanamkan kebiasaan hidup bersih dan sehat di lingkungan madrasah."),
    ("membaca-menulis-berhitung", "Membaca, Menulis, dan Berhitung", "Membaca, menulis, dan berhitung."),
    ("iqra", "Iqra", "Dasar membaca Al-Qur'an."),
    ("hizbul-wathan", "Hizbul Wathan", "Melatih kedisiplinan, kepemimpinan, dan kemandirian."),
    ("tapak-suci", "Tapak Suci", "Mengembangkan kemampuan bela diri dan karakter sportif."),
    ("futsal", "Futsal", ""),
    ("badminton", "Badminton", ""),
    ("handmade", "Handmade", ""),
    ("pildacil", "Pildacil", ""),
    ("melukis", "Melukis", ""),
    ("tari", "Tari", ""),
    ("english-club", "English Club", ""),
    ("mipa", "MIPA", ""),
)


def isi_konten_program(apps, schema_editor):
    layanan = apps.get_model("website", "Layanan").objects.using(schema_editor.connection.alias)
    for urutan, (slug, nama, deskripsi) in enumerate(KONTEN, start=12):
        uraian = deskripsi or "Pilihan kegiatan pengembangan bakat mulai kelas 3."
        program, baru = layanan.get_or_create(
            slug=slug,
            defaults={
                "nama": nama, "ringkasan": uraian, "deskripsi": uraian, "urutan": urutan,
            },
        )
        if not baru and deskripsi and program.deskripsi != deskripsi:
            layanan.filter(pk=program.pk).update(deskripsi=deskripsi)


class Migration(migrations.Migration):
    dependencies = [("website", "0014_program_unggulan")]
    operations = [migrations.RunPython(isi_konten_program)]
