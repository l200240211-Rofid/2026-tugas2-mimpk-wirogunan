from django.db import migrations

KATALOG = (
    ("ruang-kelas", "pembelajaran", "Ruang belajar yang nyaman untuk mendukung kegiatan pembelajaran dan perkembangan peserta didik."),
    ("gedung-putra", "gedung", "Gedung madrasah yang menunjang kegiatan pendidikan siswa putra."),
    ("laboratorium-komputer", "pembelajaran", "Sarana pembelajaran teknologi untuk mengembangkan keterampilan digital peserta didik."),
    ("masjid", "keagamaan", "Sarana ibadah dan pembinaan karakter Islami peserta didik."),
    ("gedung-putri", "gedung", "Gedung madrasah yang menunjang kegiatan pendidikan siswa putri."),
    ("aula-sekolah", "kegiatan", "Ruang untuk kegiatan bersama dan berbagai aktivitas madrasah."),
)

GALERI = (
    ("halaman", "Lingkungan Madrasah", "galeri-halaman.png", True),
    ("pembelajaran", "Suasana Pembelajaran", "galeri-pembelajaran.png", False),
    ("aktivitas", "Aktivitas Siswa", "galeri-aktivitas.png", True),
)


def isi_katalog(apps, schema_editor):
    alias = schema_editor.connection.alias
    fasilitas = apps.get_model("website", "Fasilitas").objects.using(alias)
    galeri = apps.get_model("website", "FotoGaleriFasilitas").objects.using(alias)

    for slug, kategori, deskripsi in KATALOG:
        fasilitas.filter(slug=slug, kategori="").update(kategori=kategori)
        fasilitas.filter(slug=slug, deskripsi_katalog="").update(deskripsi_katalog=deskripsi)

    for urutan, (slug, caption, file, ilustrasi) in enumerate(GALERI, start=1):
        galeri.get_or_create(slug=slug, defaults={
            "caption": caption, "file_publik": file, "ilustrasi": ilustrasi, "urutan": urutan,
        })


class Migration(migrations.Migration):
    dependencies = [("website", "0016_katalog_galeri_fasilitas")]
    operations = [migrations.RunPython(isi_katalog)]
