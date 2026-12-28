from django.db import migrations


PROGRAM = (
    ("tahfidz-al-quran", "Tahfidz Al-Qur'an Juz 29 dan 30",
     "Membentuk generasi Qur'ani melalui pembelajaran dan hafalan Al-Qur'an secara bertahap."),
    ("islamic-full-day-school", "Islamic Full Day School", "Pendidikan sehari penuh berbasis Islam."),
    ("hafalan-hadis-arbain", "Hafalan Hadis Arba'in", "Mengenal dan menghafal hadis."),
    ("sekolah-ramah-anak", "Sekolah Ramah Anak", "Lingkungan belajar aman dan nyaman."),
    ("sekolah-sehat", "Sekolah Sehat", "Membiasakan hidup bersih dan sehat."),
)


def isi_program(apps, schema_editor):
    layanan = apps.get_model("website", "Layanan").objects.using(schema_editor.connection.alias)
    for urutan, (slug, nama, ringkasan) in enumerate(PROGRAM, start=1):
        item, baru = layanan.get_or_create(
            slug=slug,
            defaults={"nama": nama, "ringkasan": ringkasan, "deskripsi": ringkasan, "urutan": urutan},
        )
        if not baru and slug == "tahfidz-al-quran" and item.nama == "Tahfidz Al-Qur'an":
            layanan.filter(pk=item.pk).update(nama=nama, ringkasan=ringkasan)


class Migration(migrations.Migration):
    dependencies = [("website", "0013_data_personel_wirogunan")]
    operations = [migrations.RunPython(isi_program)]
