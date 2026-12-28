from django.db import migrations


TAUTAN_RESMI = (
    ("PDM Kabupaten Sukoharjo", "https://pdmsukoharjo.or.id/"),
    ("Pimpinan Pusat Muhammadiyah", "https://muhammadiyah.or.id/"),
    ("Kementerian Agama RI", "https://kemenag.go.id/"),
)


def perbarui_tautan(apps, schema_editor):
    tautan = apps.get_model("website", "Tautan").objects.using(schema_editor.connection.alias)
    for urutan, (nama, url) in enumerate(TAUTAN_RESMI, start=1):
        item = tautan.filter(url=url).first()
        if item is None and nama == "Kementerian Agama RI":
            item = tautan.filter(
                nama="Website Resmi SDIT Al-Kautsar",
                url="https://alkautsarjaya.sch.id/",
            ).first()
        if item is None:
            tautan.create(nama=nama, url=url, urutan=urutan)
        else:
            tautan.filter(pk=item.pk).update(nama=nama, url=url, urutan=urutan)


class Migration(migrations.Migration):
    dependencies = [("website", "0010_profil_selayang_pandang")]

    operations = [migrations.RunPython(perbarui_tautan)]
