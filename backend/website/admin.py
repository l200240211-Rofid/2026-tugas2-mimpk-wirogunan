
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import GroupAdmin, UserAdmin
from django.contrib.auth.models import Group
from .management.commands.seed_berita import BERITA_WIROGUNAN

from .models import (
    Profil, Pengurus, Layanan,
    Berita, Agenda, Pesan, Tautan, Fasilitas, FotoGaleriFasilitas, HeroSlide
)


# Identitas halaman admin
admin.site.site_header = "Admin MIM PK Wirogunan"
admin.site.site_title = "Admin MIM PK Wirogunan"
admin.site.index_title = "Dashboard Pengelolaan Website"


# 1. Admin Profil
class SuperuserAdminMixin:
    def has_module_permission(self, request):
        return request.user.is_superuser and super().has_module_permission(request)

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser and super().has_view_permission(request, obj)

    def has_add_permission(self, request):
        return request.user.is_superuser and super().has_add_permission(request)

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser and super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser and super().has_delete_permission(request, obj)


User = get_user_model()
admin.site.unregister(User)
admin.site.unregister(Group)


@admin.register(User)
class UserSuperuserAdmin(SuperuserAdminMixin, UserAdmin):
    pass


@admin.register(Group)
class GroupSuperuserAdmin(SuperuserAdminMixin, GroupAdmin):
    pass


@admin.register(HeroSlide)
class HeroSlideAdmin(admin.ModelAdmin):
    list_display = ("judul", "urutan", "aktif")
    readonly_fields = ("file_publik",)


@admin.register(Profil)
class ProfilAdmin(SuperuserAdminMixin, admin.ModelAdmin):
    list_display = ("nama", "jenis", "organisasi_induk")
    search_fields = ("nama", "organisasi_induk")
    fieldsets = (
        ("Identitas dan profil", {
            "fields": (
                "nama", "nama_singkat", "jenis", "organisasi_induk", "tagline", "tentang",
                "sejarah", "selayang_nama", "selayang_deskripsi", "selayang_foto",
                "visi", "misi", "gambar_utama", "foto_selayang", "tahun_berdiri", "sambutan_kepala", "sambutan_prm",
                "nama_ketua_prm", "foto_ketua_prm",
            ),
        }),
        ("Kontak madrasah", {"fields": ("alamat", "lokasi_singkat", "telepon", "whatsapp", "email", "jam_layanan",
            "peta_putra", "peta_putri", "foto_putra", "foto_putri")}),
        ("SPMB", {
            "fields": (
                ("tahun_spmb", "tanggal_buka_spmb"),
                ("petugas_spmb_1", "whatsapp_spmb_1"),
                ("petugas_spmb_2", "whatsapp_spmb_2"),
                "brosur_depan", "brosur_belakang", "judul_spmb", "deskripsi_spmb", "status_spmb", "catatan_spmb",
            ),
        }),
        ("Media sosial", {"fields": ("instagram", "facebook", "tiktok", "youtube")}),
        ("Identitas situs", {"fields": (
            "logo", "favicon", "judul_website", "meta_deskripsi", "deskripsi_footer",
            "copyright_footer", "disclaimer_tambahan", "akreditasi", "bukti_akreditasi",
        )}),
        ("Statistik", {
            "fields": (
                ("statistik_1_label", "statistik_1_nilai"),
                ("statistik_2_label", "statistik_2_nilai"),
                ("statistik_3_label", "statistik_3_nilai"),
                ("statistik_4_label", "statistik_4_nilai"),
            ),
        }),
    )

    def has_add_permission(self, request):
        return (
            super().has_add_permission(request)
            and not Profil.objects.exists()
        )

    def has_delete_permission(self, request, obj=None):
        return False


# 2. Admin Pengurus
@admin.register(Pengurus)
class PengurusAdmin(admin.ModelAdmin):
    list_display = ("nama", "jabatan", "kategori", "pimpinan", "kepala_madrasah", "aktif", "urutan")
    search_fields = ("nama", "jabatan")
    list_filter = ("kategori", "aktif", "pimpinan", "kepala_madrasah", "periode")
    ordering = ("-pimpinan", "urutan", "id")


# 3. Admin Layanan
@admin.register(Layanan)
class LayananAdmin(admin.ModelAdmin):
    list_display = ("nama", "slug", "urutan")
    search_fields = ("nama", "deskripsi")

    prepopulated_fields = {
        "slug": ("nama",)
    }

    ordering = ("urutan",)


# 4. Admin Berita
@admin.register(Berita)
class BeritaAdmin(admin.ModelAdmin):
    slug_berita_awal = frozenset(item["slug"] for item in BERITA_WIROGUNAN)
    list_display = ("judul", "status", "tanggal_terbit")
    search_fields = ("judul", "isi")
    list_filter = ("status", "tanggal_terbit")
    date_hierarchy = "tanggal_terbit"

    prepopulated_fields = {
        "slug": ("judul",)
    }

    def get_readonly_fields(self, request, obj=None):
        fields = super().get_readonly_fields(request, obj)
        if obj and obj.slug in self.slug_berita_awal:
            return (*fields, "slug")
        return fields

    def get_prepopulated_fields(self, request, obj=None):
        if obj and obj.slug in self.slug_berita_awal:
            return {}
        return super().get_prepopulated_fields(request, obj)

    ordering = ("-tanggal_terbit",)


# 5. Admin Agenda
@admin.register(Agenda)
class AgendaAdmin(admin.ModelAdmin):
    list_display = (
        "nama_kegiatan", "tanggal_pelaksanaan", "periode", "kategori", "status",
        "prioritas_beranda", "diarsipkan",
    )
    search_fields = ("nama_kegiatan", "tempat", "keterangan")
    list_filter = ("diarsipkan", "status", "kategori", "tanggal")

    @admin.display(description="Tanggal")
    def tanggal_pelaksanaan(self, obj):
        return obj.tanggal_pelaksanaan


# 6. Admin Pesan
@admin.register(Pesan)
class PesanAdmin(admin.ModelAdmin):
    list_display = (
        "nama", "email", "subjek",
        "waktu_kirim", "sudah_dibaca"
    )

    search_fields = ("nama", "email", "subjek", "pesan")
    list_filter = ("sudah_dibaca", "waktu_kirim")

    readonly_fields = (
        "nama", "email", "subjek", "pesan", "waktu_kirim"
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


# 7. Admin Tautan
@admin.register(Tautan)
class TautanAdmin(admin.ModelAdmin):
    list_display = ("nama", "url", "urutan")
    search_fields = ("nama", "url")
    ordering = ("urutan",)


from .models import Prestasi


@admin.register(Prestasi)
class PrestasiAdmin(admin.ModelAdmin):
    list_display = (
        "judul", "peringkat", "kategori", "tingkat", "tanggal", "jenis_tanggal", "diarsipkan",
    )
    search_fields = ("judul", "peringkat", "tingkat", "deskripsi")
    list_filter = ("diarsipkan", "kategori", "jenis_tanggal", "tanggal")
    ordering = ("-tanggal", "urutan", "-id")


@admin.register(Fasilitas)
class FasilitasAdmin(admin.ModelAdmin):
    list_display = ("nama", "kategori", "jumlah", "kapasitas", "urutan")
    list_filter = ("kategori",)
    search_fields = ("nama", "deskripsi", "deskripsi_katalog")
    prepopulated_fields = {"slug": ("nama",)}

@admin.register(FotoGaleriFasilitas)
class FotoGaleriFasilitasAdmin(admin.ModelAdmin):
    list_display = ("caption", "ilustrasi", "urutan")
    list_filter = ("ilustrasi",)
    search_fields = ("caption",)
    prepopulated_fields = {"slug": ("caption",)}
