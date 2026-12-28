from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("website", "0015_konten_halaman_program")]

    operations = [
        migrations.AddField(
            model_name="fasilitas",
            name="kategori",
            field=models.CharField(
                choices=[
                    ("gedung", "Gedung"), ("pembelajaran", "Pembelajaran"),
                    ("keagamaan", "Keagamaan"), ("kegiatan", "Kegiatan"),
                ],
                default="",
                max_length=14,
            ),
        ),
        migrations.AddField(
            model_name="fasilitas",
            name="deskripsi_katalog",
            field=models.TextField(
                blank=True,
                help_text="Deskripsi khusus halaman Fasilitas. Kosongkan untuk memakai deskripsi umum.",
            ),
        ),
        migrations.CreateModel(
            name="FotoGaleriFasilitas",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("slug", models.SlugField(max_length=80, unique=True)),
                ("caption", models.CharField(max_length=150)),
                ("gambar", models.ImageField(blank=True, upload_to="galeri-fasilitas/")),
                ("file_publik", models.CharField(
                    blank=True, max_length=150,
                    help_text="Nama file cadangan di frontend/public, tanpa garis miring di awal.",
                )),
                ("ilustrasi", models.BooleanField(
                    default=False, help_text="Tandai jika foto merupakan ilustrasi berbasis dokumentasi.",
                )),
                ("urutan", models.PositiveIntegerField(default=0)),
            ],
            options={
                "ordering": ["urutan", "id"],
                "verbose_name": "Foto Galeri Fasilitas",
                "verbose_name_plural": "Foto Galeri Fasilitas",
            },
        ),
    ]
