
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import FasilitasViewSet, FotoGaleriFasilitasViewSet, PrestasiViewSet
from . import cms_views

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView
)

from .views import (
    ProfilView,
    KontakView,
    unduh_brosur,
    PengurusViewSet,
    LayananViewSet,
    BeritaViewSet,
    AgendaViewSet,
    PesanViewSet,
    TautanViewSet,
    StaffTokenView,
    SesiStafView,
    LogoutStafView,
    RingkasanPengurusView,
    KelolaBeritaViewSet,
    KelolaPesanViewSet,
)

router = DefaultRouter()

router.register("pengurus", PengurusViewSet)
router.register("layanan", LayananViewSet)
router.register("berita", BeritaViewSet)
router.register("agenda", AgendaViewSet)
router.register("pesan", PesanViewSet)
router.register("tautan", TautanViewSet)

router.register(
    "kelola/berita",
    KelolaBeritaViewSet,
    basename="kelola-berita"
)

router.register(
    "kelola/pesan",
    KelolaPesanViewSet,
    basename="kelola-pesan"
)
router.register("prestasi", PrestasiViewSet)
router.register("fasilitas", FasilitasViewSet)
router.register("galeri-fasilitas", FotoGaleriFasilitasViewSet)
router.register("kelola/struktur", cms_views.StrukturCMS, basename="kelola-struktur")
router.register("kelola/guru-karyawan", cms_views.PersonelCMS, basename="kelola-guru-karyawan")
router.register("kelola/program", cms_views.ProgramCMS, basename="kelola-program")
router.register("kelola/fasilitas", cms_views.FasilitasCMS, basename="kelola-fasilitas")
router.register("kelola/galeri-fasilitas", cms_views.GaleriCMS, basename="kelola-galeri-fasilitas")
router.register("kelola/prestasi", cms_views.PrestasiCMS, basename="kelola-prestasi")
router.register("kelola/agenda", cms_views.AgendaCMS, basename="kelola-agenda")
router.register("kelola/tautan", cms_views.TautanCMS, basename="kelola-tautan")
router.register("kelola/hero", cms_views.HeroCMS, basename="kelola-hero")
router.register("kelola/pengguna", cms_views.PenggunaCMS, basename="kelola-pengguna")
router.register("kelola/grup", cms_views.GrupCMS, basename="kelola-grup")
urlpatterns = [
    path("profil/", ProfilView.as_view(), name="profil"),
    path("kontak/", KontakView.as_view(), name="kontak"),
    path("kontak/brosur/<str:sisi>/", unduh_brosur, name="unduh-brosur"),
    path("auth/me/", SesiStafView.as_view(), name="auth-me"),
    path("auth/logout/", LogoutStafView.as_view(), name="auth-logout"),
    path("kelola/ringkasan/", RingkasanPengurusView.as_view(), name="kelola-ringkasan"),
    path("struktur/", cms_views.StrukturPublik.as_view(), name="struktur-publik"),
    path("hero/", cms_views.HeroPublik.as_view(), name="hero-publik"),
    path("kelola/profil/", cms_views.ProfilCMS.as_view(), name="kelola-profil"),
    path("kelola/spmb/", cms_views.SPMBCMS.as_view(), name="kelola-spmb"),
    path("kelola/kontak/", cms_views.KontakCMS.as_view(), name="kelola-kontak"),
    path("kelola/pengaturan/", cms_views.PengaturanCMS.as_view(), name="kelola-pengaturan"),
    path("kelola/akun/", cms_views.AkunCMS.as_view(), name="kelola-akun"),
    path("kelola/akun/password/", cms_views.UbahSandiCMS.as_view(), name="kelola-akun-password"),
    path("kelola/izin/", cms_views.DaftarIzinCMS.as_view(), name="kelola-izin"),
    path("kelola/pilihan/", cms_views.PilihanCMS.as_view(), name="kelola-pilihan"),

    path(
        "auth/token/",
        StaffTokenView.as_view(),
        name="auth-token"
    ),

    path(
        "schema/",
        SpectacularAPIView.as_view(),
        name="schema"
    ),

    path(
        "docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui"
    ),

    path("", include(router.urls)),
]
