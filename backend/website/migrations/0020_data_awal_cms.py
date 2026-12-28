from django.db import migrations
from django.utils.text import slugify


# Bagan dan foto yang telah ditampilkan di website sebelum CMS.
BAGAN = (
    ('BPH', '', None, {'x': 100, 'y': 35, 'w': 220, 'h': 70}),
    ('KEPALA MADRASAH', 'M Ibnu Haris, S.Pd.', 0, {'x': 580, 'y': 140, 'w': 240, 'h': 90, 'utama': True, 'koordinasi': True}),
    ('KOMITE', 'Ria Nur Utami', 1, {'x': 1030, 'y': 140, 'w': 240, 'h': 90, 'koordinasi': True}),
    ('BENDAHARA', '', 1, {'x': 380, 'y': 300, 'w': 240, 'h': 80}),
    ('Madrasah', 'Tri Suyamti, A.Ma', 3, {'x': 100, 'y': 250, 'w': 220, 'h': 70}),
    ('BOS', 'Yuliani, M.Pd.', 3, {'x': 100, 'y': 350, 'w': 220, 'h': 70}),
    ('WAKA UMUM', 'Nur Rohmah Isnaini, S.Pd.', 1, {'x': 800, 'y': 260, 'w': 270, 'h': 80}),
    ('OPERATOR', 'Umi Mahmudah, S.Pd.I', 1, {'x': 15, 'y': 470, 'w': 250, 'h': 90}),
    ('WAKA HUMAS & IT', 'Dewi Novitasari, S.Sos.', 1, {'x': 295, 'y': 470, 'w': 250, 'h': 90}),
    ('WAKA SARPRAS', 'Tri Sugiarto, M.Pd.', 1, {'x': 575, 'y': 470, 'w': 250, 'h': 90}),
    ('WAKA KESISWAAN', 'Mutiara Pratiwi, S.Pd.', 1, {'x': 855, 'y': 470, 'w': 250, 'h': 90}),
    ('WAKA KURIKULUM', 'Devy Imansari, S.Pd.', 1, {'x': 1135, 'y': 470, 'w': 250, 'h': 90}),
    ('Inventarisasi', '', 9, {'x': 575, 'y': 630, 'w': 120, 'h': 60, 'tim': True}),
    ('Perpustakaan', '', 9, {'x': 705, 'y': 630, 'w': 120, 'h': 60, 'tim': True}),
    ('Prestasi', '', 10, {'x': 848, 'y': 630, 'w': 84, 'h': 60, 'tim': True}),
    ('Tim ULD', '', 10, {'x': 938, 'y': 630, 'w': 84, 'h': 60, 'tim': True}),
    ('Extra', '', 10, {'x': 1028, 'y': 630, 'w': 84, 'h': 60, 'tim': True}),
    ('Keagamaan', '', 11, {'x': 1135, 'y': 630, 'w': 120, 'h': 60, 'tim': True}),
    ('Tahfidz', '', 11, {'x': 1265, 'y': 630, 'w': 120, 'h': 60, 'tim': True}),
    ('Seluruh Guru, Tenaga Pendidik dan Wali Kelas 1–6', '', 1, {'x': 340, 'y': 760, 'w': 720, 'h': 65, 'utama': True}),
)
WAJIB = ("hizbul-wathan", "tapak-suci")
PILIHAN = ("futsal", "badminton", "handmade", "pildacil", "melukis", "tari", "english-club", "mipa")


def data_awal(apps, schema_editor):
    db = schema_editor.connection.alias
    jabatan = apps.get_model("website", "JabatanOrganisasi").objects.using(db)
    pengurus = apps.get_model("website", "Pengurus").objects.using(db)
    slide = apps.get_model("website", "HeroSlide").objects.using(db)
    program = apps.get_model("website", "Layanan").objects.using(db)
    profil = apps.get_model("website", "Profil").objects.using(db)
    fasilitas = apps.get_model("website", "Fasilitas").objects.using(db)

    personel_by_name = {slugify(item.nama): item for item in pengurus.filter(aktif=True)}
    ids = []
    for indeks, (nama, orang, atasan, posisi) in enumerate(BAGAN):
        personel = personel_by_name.get(slugify(orang)) if orang else None
        item, _ = jabatan.get_or_create(urutan=indeks, defaults={
            "nama": nama, "nama_tampil": "" if personel else orang, "pengurus_id": personel.pk if personel else None,
            "atasan_id": ids[atasan] if atasan is not None else None, "posisi": {**posisi, "indeks": indeks},
        })
        ids.append(item.pk)

    for urutan in (1, 2):
        slide.get_or_create(urutan=urutan, defaults={"file_publik": f"hero-wirogunan-hd-{urutan}.jpg"})

    program.filter(slug__in=WAJIB).update(kategori="wajib")
    program.filter(slug__in=PILIHAN).update(kategori="pilihan")
    program.filter(slug__in=("tahfidz-al-quran", "islamic-full-day-school", "hafalan-hadis-arbain",
                            "sekolah-ramah-anak", "sekolah-sehat")).update(unggulan=True)
    beranda = list(fasilitas.order_by("urutan", "pk").values_list("pk", flat=True)[:3])
    fasilitas.exclude(pk__in=beranda).update(tampil_beranda=False)

    # Ganti nilai seed lama saja, sehingga suntingan madrasah tetap tersimpan.
    data_lama = profil.filter(pk=1)
    data_lama.filter(**{'nama': 'SDIT Muhammadiyah Al-Kautsar'}).update(nama='MI Muhammadiyah Program Khusus Wirogunan')
    data_lama.filter(**{'nama_singkat': 'SDIT Al-Kautsar'}).update(nama_singkat='MIM PK Wirogunan')
    data_lama.filter(**{'organisasi_induk': 'PDM Kabupaten Sukoharjo'}).update(organisasi_induk='PRM Wirogunan')
    data_lama.filter(**{'tagline': 'The School of Excellence'}).update(tagline='Islami, Cerdas, dan Mandiri')
    data_lama.filter(**{'alamat': 'Jl. Cendana II RT 03 RW 03, Gumpang, Kecamatan Kartasura, Kabupaten Sukoharjo, Jawa Tengah'}).update(alamat='Kranggan Kulon, Wirogunan, Kartasura, Sukoharjo')
    data_lama.filter(**{'telepon': '02717652586'}).update(telepon='')
    data_lama.filter(**{'tentang': 'SDIT Muhammadiyah Al-Kautsar merupakan sekolah dasar Islam terpadu di Gumpang, Kartasura, Kabupaten Sukoharjo. Sekolah mengembangkan pendidikan akademik dan pembentukan karakter Islami.'}).update(tentang='')
    data_lama.filter(**{'sejarah': 'Gagasan pendirian sekolah muncul pada tahun 2002 dari sejumlah tokoh masyarakat Gumpang. Pada tahun 2003, gagasan tersebut diwujudkan melalui pengembangan Madrasah Ibtidaiyah Muhammadiyah 6 Gumpang menjadi SDIT Muhammadiyah Al-Kautsar.'}).update(sejarah='')
    data_lama.filter(**{'visi': 'Mewujudkan generasi beriman, bertakwa, berprestasi dalam ilmu pengetahuan dan teknologi, berkarakter Islami, serta peduli lingkungan.'}).update(visi='')
    data_lama.filter(**{'misi': 'Memperkuat pemahaman dan pengamalan Islam.\nMenyelenggarakan pembelajaran kreatif dan efektif.\nMengembangkan kreativitas dan kemampuan siswa.\nMenyelenggarakan pendidikan yang komprehensif.\nMembentuk karakter Islami.\nMenumbuhkan kepedulian terhadap lingkungan.'}).update(misi='')
    data_lama.filter(**{'statistik_1_nilai': 2003}).update(statistik_1_nilai=2015)
    data_lama.filter(**{'statistik_2_nilai': 705, 'statistik_2_label': 'Siswa (Data Referensi)'}).update(statistik_2_nilai=None)
    data_lama.filter(**{'statistik_3_nilai': 53, 'statistik_3_label': 'Pendidik dan Tendik'}).update(statistik_3_nilai=None)

    # Impor salinan yang sebelumnya tampil pada halaman publik.
    profil.filter(**{'sejarah': ''}).update(sejarah='MI Muhammadiyah Program Khusus Wirogunan (MIM PK Wirogunan) didirikan pada tahun 2015 atas inisiatif Pimpinan Ranting Muhammadiyah melalui musyawarah untuk mendirikan lembaga pendidikan bagi masyarakat Wirogunan.\n\nPendirian madrasah dilatarbelakangi oleh kebutuhan masyarakat terhadap pendidikan yang tidak hanya mengutamakan ilmu pengetahuan, tetapi juga pendidikan agama Islam.\n\nBerawal dari tanah yang diwakafkan dan dua ruang kelas, MIM PK Wirogunan terus berkembang dengan tujuan mewujudkan generasi yang Islami, cerdas, dan mandiri.')
    profil.filter(**{'visi': ''}).update(visi='Terwujudnya generasi idaman yaitu\nIslami, cerdas, mandiri.')
    profil.filter(**{'misi': ''}).update(misi="Menyiapkan generasi mandiri yang unggul di bidang dunia dan agama.\nMewujudkan sumber daya manusia yang berprestasi sesuai dengan perkembangan zaman.\nMenumbuhkan penghayatan dan pemahaman ajaran agama yang sesuai dengan Al-Qur'an dan Sunnah sehingga terbentuk iman dan akhlak yang mulia.\nMenciptakan sekolah yang bersih, rapi, dan Islami.")
    profil.filter(**{'sambutan_kepala': ''}).update(sambutan_kepala="Assalamu'alaikum Warahmatullahi Wabarakatuh.\n\nSegala puji hanya bagi Allah Rabb semesta alam, shalawat serta salam semoga tercurah kepada junjungan kita, Nabi Muhammad SAW.\n\nPada kesempatan ini saya ucapkan selamat kepada seluruh santriwan-santriwati yang telah menyelesaikan pembelajarannya di MIM PK Wirogunan. Semoga kesuksesan menyertai ananda sekalian di masa mendatang.\n\nDi era globalisasi seperti sekarang ini banyak tantangan yang akan kalian hadapi. Teruslah berjuang meraih asa dan cita. Karena tidak ada kesuksesan tanpa perjuangan. Proses yang panjang dan melelahkan pasti akan kalian hadapi.\n\nMeski begitu, kalian harus tetap tangguh dan jangan pernah meninggalkan sholat lima waktu, karena Allah akan selalu menolong hamba-Nya yang senantiasa meminta pertolongan kepada-Nya.\n\nSelamat berjuang anak-anakku. Kalian adalah generasi penerus bangsa. Jadilah generasi yang tangguh, kuat iman, dan selalu bertakwa kepada Allah Ta'ala.\n\nDoa kami insyaallah selalu menyertai kalian menuju kesuksesan dunia dan akhirat.\n\nWassalamu'alaikum Warahmatullahi Wabarakatuh.")
    profil.filter(**{'sambutan_prm': ''}).update(sambutan_prm="Assalamu'alaikum Warahmatullahi Wabarakatuh.\n\nTiada kata yang paling mulia kita ucapkan hanyalah ucapan puji syukur yang tak terhingga dan terus memberikan kesehatan dan keselamatan kepada kita.\n\nSholawat dan salam tidak lupa kita panjatkan kepada junjungan kita Nabi Agung Muhammad SAW, beserta keluarga, sahabat dan kita semua selaku umatnya yang selalu setia mengamalkan ajaran-ajaran Islam yang dapat memanusiakan manusia yang sampai saat ini kita rasakan.\n\nMIM PK Wirogunan adalah sekolah yang berkomitmen dalam pengembangan generasi muda Islam yang lebih cerah dan mencerahkan. Ke depan para pengurus dan para ustadz-ustadzah diharapkan untuk menumbuhkan karakter yang terpuji yang dilandasi pada ajaran Islam, mandiri, saling menghargai dan mempunyai kepekaan sosial serta membekali anak didik dengan ajaran Islam yang komprehensif.\n\nMasa lalu, masa kini dan masa mendatang kita jadikan sebagai tantangan yang cukup berat. Harapan saya MIM PK Wirogunan dan alumninya dapat memberikan kontribusi yang baik terhadap lingkungan yang ada di Wirogunan Kartasura khususnya dan bahkan Indonesia pada umumnya.\n\nSelain itu kerja sama seluruh pihak terkait dan lembaga-lembaga lainnya, baik langsung maupun tidak langsung menjadi hal yang penting untuk meningkatkan kualitas dan mutu MIM PK Wirogunan.\n\nAkhirnya kami berharap, semoga tujuan mulia kita dapat tercapai dengan baik dan selalu mendapat ridho Allah SWT, Aamiin.")


class Migration(migrations.Migration):
    dependencies = [("website", "0019_bidang_cms")]
    operations = [migrations.RunPython(data_awal, migrations.RunPython.noop)]
