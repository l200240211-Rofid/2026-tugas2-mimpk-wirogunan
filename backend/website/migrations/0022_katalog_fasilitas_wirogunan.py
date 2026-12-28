from django.db import migrations


SUMBER_LAMA = "https://eprints.ums.ac.id/98423/1/naspub.pdf#page=8"
PROFIL_MADRASAH = "https://www.instagram.com/mimpkwirogunan/"
KATALOG = (
    ("ruang-kelas", "Ruang Kelas", "pembelajaran",
     "Ruang belajar untuk kegiatan pembelajaran siswa.",
     "Ruang belajar yang nyaman untuk mendukung kegiatan pembelajaran dan perkembangan peserta didik."),
    ("gedung-putra", "Gedung Putra", "gedung",
     "Gedung Putra MIM PK Wirogunan digunakan untuk menunjang kegiatan pembelajaran peserta didik putra.",
     "Gedung madrasah yang menunjang kegiatan pendidikan siswa putra."),
    ("laboratorium-komputer", "Laboratorium Komputer", "pembelajaran",
     "Ruang untuk kegiatan pembelajaran yang menggunakan komputer.",
     "Sarana pembelajaran teknologi untuk mengembangkan keterampilan digital peserta didik."),
    ("masjid", "Masjid", "keagamaan",
     "Tempat ibadah di lingkungan sekolah.",
     "Sarana ibadah dan pembinaan karakter Islami peserta didik."),
    ("gedung-putri", "Gedung Putri", "gedung",
     "Gedung Putri MIM PK Wirogunan digunakan untuk menunjang kegiatan pembelajaran peserta didik putri.",
     "Gedung madrasah yang menunjang kegiatan pendidikan siswa putri."),
    ("aula-sekolah", "Aula Sekolah", "kegiatan",
     "Ruang untuk kegiatan bersama warga sekolah.",
     "Ruang untuk kegiatan bersama dan berbagai aktivitas madrasah."),
)


def isi_katalog_wirogunan(apps, schema_editor):
    fasilitas = apps.get_model("website", "Fasilitas").objects.using(schema_editor.connection.alias)
    # Arsipkan dua item dari katalog lama dengan identitas masing-masing.
    fasilitas.filter(slug__in=("perpustakaan", "ruang-uks")).update(aktif=False, tampil_beranda=False)
    for urutan, (slug, nama, kategori, deskripsi, deskripsi_katalog) in enumerate(KATALOG, start=1):
        fasilitas.get_or_create(slug=slug, defaults={
            "nama": nama,
            "kategori": kategori,
            "deskripsi": deskripsi,
            "deskripsi_katalog": deskripsi_katalog,
            "sumber": PROFIL_MADRASAH,
            "urutan": urutan,
            "tampil_beranda": urutan <= 3,
        })
        fasilitas.filter(slug=slug, sumber=SUMBER_LAMA).update(sumber=PROFIL_MADRASAH)


class Migration(migrations.Migration):
    dependencies = [("website", "0021_foto_sambutan_prm")]
    operations = [migrations.RunPython(isi_katalog_wirogunan, migrations.RunPython.noop)]
