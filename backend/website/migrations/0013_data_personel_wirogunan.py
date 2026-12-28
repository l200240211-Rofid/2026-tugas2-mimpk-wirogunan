from django.db import migrations
from django.db.models import Q
from django.utils.text import slugify


PERSONEL = (
    ("M. Ibnu Haris, S.Pd.", "Kepala MIM PK Wirogunan", "kepala", True),
    ("Nur Rohmah Isnaini, S.Pd.", "Waka Umum", "guru", True),
    ("Devy Imansari, S.Pd.", "Waka Kurikulum", "guru", True),
    ("Mutiara Pratiwi, S.Pd.", "Waka Kesiswaan", "guru", True),
    ("Tri Sugiarto, M.Pd.", "Waka Sarpras", "guru", True),
    ("Dewi Novitasari, S.Sos.", "Waka Humas & IT", "guru", True),
    ("Tri Suyamti, A.Ma.", "Bendahara Madrasah", "guru", True),
    ("Yuliani, M.Pd.", "Bendahara BOS", "guru", True),
    ("Hilda Miftahul H., S.Pd.", "Guru", "guru", False),
    ("Rina Nurul K., S.Pd.", "Guru", "guru", False),
    ("Khoirun Nisa' N. R., S.Psi.", "Guru", "guru", False),
    ("Nabilatus S., S.Pd.", "Guru", "guru", False),
    ("Umi Nisa U., M.Psi.", "Guru", "guru", False),
    ("Fauziyah Nur R., M.Pd.", "Guru", "guru", False),
    ("Salwa Afroyani, S.Pd.", "Guru", "guru", False),
    ("Latifatul Marati, S.Pd.", "Guru", "guru", False),
    ("Fatimatuz Zahra, S.Pd.", "Guru", "guru", False),
    ("Tania Aulia A., A.Md.", "Guru", "guru", False),
    ("Nassa Mar'atul J., A.Md.", "Guru", "guru", False),
    ("Yusuf Effendy, S.Pd.", "Guru", "guru", False),
    ("Umi Mahmudah, S.Pd.I.", "Operator Madrasah", "karyawan", False),
    ("Izza Mahdiana A. H., S.Pd.", "Karyawan", "karyawan", False),
)


def isi_personel(apps, schema_editor):
    personel = apps.get_model("website", "Pengurus").objects.using(schema_editor.connection.alias)
    personel.filter(
        Q(nama__iexact="Ibrahim Kholid") | Q(nama__istartswith="Ibrahim Kholid,")
    ).update(aktif=False)

    for urutan, (nama, jabatan, kategori, pimpinan) in enumerate(PERSONEL):
        kode = f"wirogunan-{slugify(nama)}"
        if personel.filter(kode_data=kode).exists():
            continue

        data = {
            "kode_data": kode, "nama": nama, "jabatan": jabatan, "kategori": kategori,
            "pimpinan": pimpinan, "kepala_madrasah": kategori == "kepala", "urutan": urutan,
        }
        lama = personel.filter(nama__iexact=nama, kode_data__isnull=True).first()
        if lama:
            personel.filter(pk=lama.pk).update(**data)
        else:
            personel.create(**data)


class Migration(migrations.Migration):
    dependencies = [("website", "0012_pengurus_direktori")]

    operations = [migrations.RunPython(isi_personel)]
