
from datetime import date

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.utils import timezone
from django.utils.text import slugify


# Membuat slug otomatis dan unik
def buat_slug(instance, teks):
    model = type(instance)
    dasar = slugify(teks)[:180] or "item"
    slug = dasar
    nomor = 1

    while model.objects.filter(slug=slug).exclude(
        pk=instance.pk
    ).exists():
        slug = f"{dasar}-{nomor}"
        nomor += 1

    return slug


nomor_whatsapp = RegexValidator(
    r"^(?:0|\+?62)[1-9](?:[ -]?\d){7,12}\Z",
    "Masukkan nomor WhatsApp Indonesia yang diawali 0 atau 62.",
)


# 1. Profil sekolah
class Profil(models.Model):
    gambar_disembunyikan = models.JSONField(default=list, db_default=[], blank=True, editable=False)
    class StatusSPMB(models.TextChoices):
        DIBUKA = "dibuka", "Dibuka"
        DITUTUP = "ditutup", "Ditutup"
        INFORMASI = "informasi", "Informasi"

    JENIS = [
        ("PRM", "PRM"),
        ("pendidikan", "AUM Pendidikan"),
        ("kesehatan", "AUM Kesehatan"),
        ("sosial", "AUM Sosial"),
        ("ekonomi", "AUM Ekonomi"),
        ("lainnya", "AUM Lainnya"),
    ]

    id = models.PositiveSmallIntegerField(
        primary_key=True, default=1, editable=False
    )

    nama = models.CharField(max_length=200)
    nama_singkat = models.CharField(max_length=100)
    jenis = models.CharField(max_length=20, choices=JENIS)
    organisasi_induk = models.CharField(max_length=200, blank=True)
    tagline = models.CharField(max_length=200, blank=True)
    tahun_berdiri = models.PositiveSmallIntegerField(default=2015, null=True, blank=True)
    sambutan_kepala = models.TextField(blank=True)
    sambutan_prm = models.TextField(blank=True)
    nama_ketua_prm = models.CharField(max_length=150, default="Dr. H. Dzanurusyamsi, M.H.")
    foto_ketua_prm = models.ImageField(upload_to="profil/", blank=True)
    tentang = models.TextField(blank=True)
    sejarah = models.TextField(blank=True)
    selayang_nama = models.CharField(
        max_length=200, default="MI Muhammadiyah Program Khusus Wirogunan"
    )
    selayang_deskripsi = models.TextField(default=(
        "MIM PK Wirogunan didirikan pada tahun 2015 atas inisiatif Pimpinan Ranting "
        "Muhammadiyah Wirogunan. Berawal dari tanah wakaf dan dua ruang kelas, madrasah "
        "ini hadir untuk memenuhi kebutuhan pendidikan masyarakat sekitar. MIM PK "
        "Wirogunan mengintegrasikan pendidikan akademik, nilai-nilai keislaman, dan "
        "pembentukan karakter untuk mewujudkan generasi Islami, cerdas, dan mandiri."
    ))
    selayang_foto = models.CharField(
        max_length=150,
        default="selayang-wirogunan-hd.png",
        help_text="Nama file di frontend/public, tanpa garis miring di awal.",
    )
    foto_selayang = models.ImageField(upload_to="profil/", blank=True)
    visi = models.TextField(blank=True)
    misi = models.TextField(blank=True)

    alamat = models.TextField(blank=True)
    telepon = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    jam_layanan = models.CharField(max_length=200, blank=True)
    lokasi_singkat = models.CharField(max_length=180, default="Wirogunan, Kartasura, Sukoharjo")
    whatsapp = models.CharField(max_length=30, blank=True, validators=[nomor_whatsapp])
    peta_putra = models.URLField(max_length=500, blank=True)
    peta_putri = models.URLField(max_length=500, blank=True)
    foto_putra = models.ImageField(upload_to="gedung/", blank=True)
    foto_putri = models.ImageField(upload_to="gedung/", blank=True)
    tahun_spmb = models.CharField("tahun ajaran SPMB", max_length=20, default="2027/2028")
    tanggal_buka_spmb = models.DateField("tanggal buka SPMB", default=date(2026, 8, 26), null=True, blank=True)
    judul_spmb = models.CharField(max_length=150, default="Brosur SPMB")
    deskripsi_spmb = models.TextField(default="Informasi pendaftaran, persyaratan, biaya masuk, program dan fasilitas.")
    status_spmb = models.CharField(max_length=12, choices=StatusSPMB, default=StatusSPMB.DIBUKA)
    catatan_spmb = models.TextField(blank=True)
    petugas_spmb_1 = models.CharField(max_length=100, default="Usth. Isna")
    whatsapp_spmb_1 = models.CharField(
        "WhatsApp petugas SPMB 1", max_length=30, default="0822 2317 4436", validators=[nomor_whatsapp],
    )
    petugas_spmb_2 = models.CharField(max_length=100, default="Usth. Yamti")
    whatsapp_spmb_2 = models.CharField(
        "WhatsApp petugas SPMB 2", max_length=30, default="0895 3630 04357", validators=[nomor_whatsapp],
    )
    brosur_depan = models.ImageField(upload_to="spmb/", blank=True)
    brosur_belakang = models.ImageField(upload_to="spmb/", blank=True)
    instagram = models.URLField(max_length=500, default="https://www.instagram.com/mimpkwirogunan/")
    facebook = models.URLField(max_length=500, default="https://www.facebook.com/mimpkwirogunan")
    tiktok = models.URLField(max_length=500, default="https://www.tiktok.com/@mimpkwirogunan")
    youtube = models.URLField(max_length=500, default="https://www.youtube.com/@mimpkwirogunan")
    logo = models.ImageField(upload_to="identitas/", blank=True)
    favicon = models.ImageField(upload_to="identitas/", blank=True)
    judul_website = models.CharField(max_length=120, default="MIM PK Wirogunan")
    meta_deskripsi = models.CharField(max_length=155, blank=True)
    deskripsi_footer = models.TextField(blank=True)
    copyright_footer = models.CharField(max_length=200, blank=True)
    disclaimer_tambahan = models.TextField(blank=True)
    akreditasi = models.CharField(max_length=30, blank=True)
    bukti_akreditasi = models.URLField(max_length=500, blank=True)

    gambar_utama = models.ImageField(
        upload_to="profil/", blank=True
    )

    statistik_1_label = models.CharField(max_length=100, blank=True)
    statistik_1_nilai = models.PositiveIntegerField(null=True, blank=True)

    statistik_2_label = models.CharField(max_length=100, blank=True)
    statistik_2_nilai = models.PositiveIntegerField(null=True, blank=True)

    statistik_3_label = models.CharField(max_length=100, blank=True)
    statistik_3_nilai = models.PositiveIntegerField(null=True, blank=True)

    statistik_4_label = models.CharField(max_length=100, blank=True)
    statistik_4_nilai = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        verbose_name_plural = "Profil"
        permissions = [
            ("kelola_spmb", "Dapat mengelola informasi SPMB"),
            ("kelola_kontak", "Dapat mengelola kontak madrasah"),
            ("kelola_website", "Dapat mengelola pengaturan website"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(id=1),
                name="profil_hanya_satu",
            )
        ]

    def __str__(self):
        return self.nama

    def clean(self):
        if self.akreditasi and not self.bukti_akreditasi:
            raise ValidationError({"bukti_akreditasi": "Sertakan tautan bukti resmi akreditasi."})


# 2. Pengurus sekolah
class Pengurus(models.Model):
    class Kategori(models.TextChoices):
        GURU = "guru", "Guru"
        KARYAWAN = "karyawan", "Karyawan"
        KEPALA = "kepala", "Kepala Madrasah"

    nama = models.CharField(max_length=150)
    gelar = models.CharField(max_length=80, blank=True)
    jabatan = models.CharField(max_length=150)
    periode = models.CharField(max_length=50, blank=True)
    foto = models.ImageField(
        upload_to="pengurus/", blank=True
    )
    urutan = models.PositiveIntegerField(default=0)
    kategori = models.CharField(max_length=10, choices=Kategori, blank=True)
    aktif = models.BooleanField(default=True)
    pimpinan = models.BooleanField(default=False)
    kepala_madrasah = models.BooleanField(default=False)
    kode_data = models.SlugField(max_length=80, null=True, unique=True, editable=False)

    class Meta:
        ordering = ["urutan", "id"]
        verbose_name_plural = "Pengurus"
        constraints = [
            models.UniqueConstraint(
                fields=["kepala_madrasah"],
                condition=models.Q(aktif=True, kepala_madrasah=True),
                name="pengurus_satu_kepala_aktif",
            )
        ]

    def clean(self):
        if self.kepala_madrasah != (self.kategori == self.Kategori.KEPALA):
            raise ValidationError({"kategori": "Kategori dan penanda kepala madrasah harus sesuai."})
        if self.kepala_madrasah and not self.pimpinan:
            raise ValidationError({"pimpinan": "Kepala madrasah termasuk pimpinan."})

    def __str__(self):
        return f"{self.nama} - {self.jabatan}"


class JabatanOrganisasi(models.Model):
    gambar_disembunyikan = models.JSONField(default=list, db_default=[], blank=True, editable=False)
    nama = models.CharField(max_length=150)
    pengurus = models.ForeignKey(Pengurus, on_delete=models.SET_NULL, null=True, blank=True)
    nama_tampil = models.CharField(max_length=150, blank=True)
    foto = models.ImageField(upload_to="struktur/", blank=True)
    atasan = models.ForeignKey("self", on_delete=models.PROTECT, null=True, blank=True, related_name="bawahan")
    urutan = models.PositiveIntegerField(default=0)
    aktif = models.BooleanField(default=True)
    posisi = models.JSONField(default=dict, editable=False)

    class Meta:
        ordering = ["urutan", "pk"]
        verbose_name_plural = "Jabatan organisasi"

    def __str__(self):
        return self.nama


class HeroSlide(models.Model):
    gambar = models.ImageField(upload_to="hero/", blank=True)
    file_publik = models.CharField(max_length=100, blank=True, editable=False)
    judul = models.CharField(max_length=180, blank=True)
    subtitle = models.CharField(max_length=200, blank=True)
    urutan = models.PositiveIntegerField(default=0)
    aktif = models.BooleanField(default=True)

    class Meta:
        ordering = ["urutan", "pk"]
        verbose_name_plural = "Slide hero"

    def __str__(self):
        return self.judul or f"Slide {self.pk}"


# 3. Layanan atau program sekolah
class Layanan(models.Model):
    gambar_disembunyikan = models.JSONField(default=list, db_default=[], blank=True, editable=False)
    class Kategori(models.TextChoices):
        UTAMA = "utama", "Program utama"
        WAJIB = "wajib", "Ekstrakurikuler wajib"
        PILIHAN = "pilihan", "Ekstrakurikuler pilihan"
    nama = models.CharField(max_length=200)
    slug = models.SlugField(
        max_length=200, unique=True, blank=True
    )
    ringkasan = models.TextField()
    deskripsi = models.TextField()
    gambar = models.ImageField(
        upload_to="layanan/", blank=True
    )
    urutan = models.PositiveIntegerField(default=0)
    kategori = models.CharField(max_length=10, choices=Kategori, default=Kategori.UTAMA)
    ikon = models.CharField(max_length=20, choices=[
        ("buku", "Buku"), ("sekolah", "Sekolah"), ("piala", "Piala"), ("kalender", "Kalender"),
        ("seni", "Seni"), ("olahraga", "Olahraga"), ("bahasa", "Bahasa"),
    ], blank=True)
    unggulan = models.BooleanField(default=False)
    aktif = models.BooleanField(default=True)

    class Meta:
        ordering = ["urutan", "id"]
        verbose_name_plural = "Layanan"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = buat_slug(self, self.nama)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nama


# Custom QuerySet untuk berita publik
class BeritaQuerySet(models.QuerySet):
    def terbit(self):
        return self.filter(
            status="terbit",
            tanggal_terbit__lte=timezone.now()
        )


# 4. Berita sekolah
class Berita(models.Model):
    STATUS = [
        ("draf", "Draf"),
        ("terbit", "Terbit"),
    ]

    judul = models.CharField(max_length=200)
    slug = models.SlugField(
        max_length=200, unique=True, blank=True
    )
    ringkasan = models.TextField()
    isi = models.TextField()
    gambar_sampul = models.ImageField(
        upload_to="berita/", blank=True
    )
    tanggal_terbit = models.DateTimeField(default=timezone.now)
    status = models.CharField(
        max_length=10, choices=STATUS, default="draf"
    )

    objects = BeritaQuerySet.as_manager()

    class Meta:
        ordering = ["-tanggal_terbit", "-id"]
        verbose_name_plural = "Berita"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = buat_slug(self, self.judul)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.judul


# 5. Agenda sekolah
class Agenda(models.Model):
    class Kategori(models.TextChoices):
        AKADEMIK = "akademik", "Akademik"
        KEAGAMAAN = "keagamaan", "Keagamaan"
        KEGIATAN_SISWA = "kegiatan_siswa", "Kegiatan siswa"
        PENERIMAAN = "penerimaan", "Penerimaan murid baru"

    class Status(models.TextChoices):
        TERJADWAL = "terjadwal", "Terjadwal"
        BERLANGSUNG = "berlangsung", "Sedang Berlangsung"
        TENTATIF = "tentatif", "Tentatif"
        SELESAI = "selesai", "Selesai"

    nama_kegiatan = models.CharField(max_length=200)
    tanggal = models.DateField(
        null=True, blank=True, help_text="Isi jika tanggal pasti dan jam mulai belum diketahui."
    )
    waktu_mulai = models.DateTimeField(null=True, blank=True)
    tanggal_selesai = models.DateField(null=True, blank=True)
    waktu_selesai = models.DateTimeField(null=True, blank=True)
    gambar = models.ImageField(upload_to="agenda/", blank=True)
    periode = models.CharField(max_length=100, blank=True)
    kategori = models.CharField(max_length=20, choices=Kategori, blank=True)
    status = models.CharField(max_length=12, choices=Status, default=Status.TERJADWAL)
    ringkasan = models.CharField(max_length=280, blank=True)
    tempat = models.CharField(max_length=200, blank=True)
    keterangan = models.TextField(blank=True)
    prioritas_beranda = models.PositiveSmallIntegerField(
        null=True, blank=True, help_text="Angka lebih kecil tampil lebih dulu di Beranda."
    )
    diarsipkan = models.BooleanField(default=False)

    @property
    def tanggal_pelaksanaan(self):
        if self.waktu_mulai:
            return timezone.localdate(self.waktu_mulai, timezone=timezone.get_default_timezone())
        return self.tanggal

    def clean(self):
        if self.status == self.Status.TERJADWAL and not (self.tanggal or self.waktu_mulai):
            raise ValidationError({"tanggal": "Agenda terjadwal memerlukan tanggal pasti."})

    class Meta:
        ordering = ["waktu_mulai"]
        verbose_name_plural = "Agenda"

    def __str__(self):
        return self.nama_kegiatan


# 6. Pesan masuk
class Pesan(models.Model):
    nama = models.CharField(max_length=150)
    email = models.EmailField()
    subjek = models.CharField(max_length=200)
    pesan = models.TextField()
    waktu_kirim = models.DateTimeField(auto_now_add=True)
    sudah_dibaca = models.BooleanField(default=False)

    class Meta:
        ordering = ["-waktu_kirim"]
        verbose_name_plural = "Pesan Masuk"

    def __str__(self):
        return self.subjek


# 7. Tautan terkait
class Tautan(models.Model):
    nama = models.CharField(max_length=150)
    url = models.URLField(max_length=500)
    urutan = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["urutan", "id"]
        verbose_name_plural = "Tautan"

    def __str__(self):
        return self.nama


# 8. Prestasi sekolah
class Prestasi(models.Model):
    class Kategori(models.TextChoices):
        AKADEMIK = "akademik", "Akademik"
        NONAKADEMIK = "nonakademik", "Nonakademik"

    class JenisTanggal(models.TextChoices):
        LOMBA = "lomba", "Tanggal Lomba"
        PUBLIKASI = "publikasi", "Publikasi"

    judul = models.CharField(max_length=200)
    peserta = models.CharField(max_length=200, blank=True)
    kelas = models.CharField(max_length=50, blank=True)
    kompetisi = models.CharField(max_length=200, blank=True)
    terbit = models.BooleanField(default=True)
    peringkat = models.CharField(max_length=100)
    tingkat = models.CharField(max_length=100, blank=True)
    kategori = models.CharField(max_length=12, choices=Kategori, blank=True)
    tanggal = models.DateField(null=True, blank=True)
    tanggal_selesai = models.DateField(null=True, blank=True)
    jenis_tanggal = models.CharField(
        max_length=10, choices=JenisTanggal, default=JenisTanggal.LOMBA
    )
    deskripsi = models.TextField(blank=True)

    gambar = models.ImageField(upload_to="prestasi/", blank=True)
    poster_publik = models.CharField(
        max_length=150,
        blank=True,
        help_text="Nama file di frontend/public. Gunakan kolom gambar untuk mengunggah poster.",
        validators=[RegexValidator(
            r"\A[a-zA-Z0-9_-]+\.(?:png|jpg|jpeg|webp|avif)\Z",
            "Masukkan nama file poster, misalnya prestasi-kurva.png.",
        )],
    )

    sumber = models.URLField(max_length=500)
    urutan = models.PositiveIntegerField(default=0)
    diarsipkan = models.BooleanField(default=False)
    kode_data = models.SlugField(max_length=80, null=True, unique=True, editable=False)

    class Meta:
        ordering = ["urutan", "-id"]
        verbose_name_plural = "Prestasi"

    def clean(self):
        if self.tanggal_selesai and (
            self.jenis_tanggal != self.JenisTanggal.LOMBA
            or not self.tanggal
            or self.tanggal_selesai < self.tanggal
        ):
            raise ValidationError({
                "tanggal_selesai": "Tanggal selesai harus sama dengan atau setelah tanggal lomba."
            })

    def __str__(self):
        return f"{self.peringkat} - {self.judul}"


class Fasilitas(models.Model):
    gambar_disembunyikan = models.JSONField(default=list, db_default=[], blank=True, editable=False)
    class Kategori(models.TextChoices):
        GEDUNG = "gedung", "Gedung"
        PEMBELAJARAN = "pembelajaran", "Pembelajaran"
        KEAGAMAAN = "keagamaan", "Keagamaan"
        KEGIATAN = "kegiatan", "Kegiatan"

    nama = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    gambar = models.ImageField(upload_to="fasilitas/", blank=True)
    deskripsi = models.TextField()
    kategori = models.CharField(max_length=14, choices=Kategori, default="")
    deskripsi_katalog = models.TextField(
        blank=True, help_text="Deskripsi khusus halaman Fasilitas. Kosongkan untuk memakai deskripsi umum."
    )
    jumlah = models.PositiveIntegerField(null=True, blank=True)
    kapasitas = models.PositiveIntegerField(null=True, blank=True)
    kelengkapan = models.TextField(blank=True)
    sumber = models.URLField(max_length=500)
    urutan = models.PositiveIntegerField(default=0)
    aktif = models.BooleanField(default=True)
    tampil_beranda = models.BooleanField(default=True)

    class Meta:
        ordering = ["urutan", "id"]
        verbose_name = "Fasilitas"
        verbose_name_plural = "Fasilitas"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = buat_slug(self, self.nama)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nama

class FotoGaleriFasilitas(models.Model):
    slug = models.SlugField(max_length=80, unique=True)
    caption = models.CharField(max_length=150)
    gambar = models.ImageField(upload_to="galeri-fasilitas/", blank=True)
    file_publik = models.CharField(
        max_length=150, blank=True,
        help_text="Nama file cadangan di frontend/public, tanpa garis miring di awal.",
    )
    ilustrasi = models.BooleanField(
        default=False, help_text="Tandai jika foto merupakan ilustrasi berbasis dokumentasi."
    )
    urutan = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["urutan", "id"]
        verbose_name = "Foto Galeri Fasilitas"
        verbose_name_plural = "Foto Galeri Fasilitas"

    def __str__(self):
        return self.caption
