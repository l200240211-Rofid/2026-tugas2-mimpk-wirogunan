
from pathlib import PurePosixPath

from django.db.models import Count, F, Q
from django.db.models.functions import Coalesce, TruncDate
from django.http import FileResponse, Http404
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from drf_spectacular.utils import extend_schema
from rest_framework import (
    viewsets, generics, mixins, filters
)
from rest_framework.permissions import AllowAny
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.throttling import AnonRateThrottle, SimpleRateThrottle
from rest_framework.parsers import (
    JSONParser, MultiPartParser, FormParser
)
from rest_framework.authtoken.views import ObtainAuthToken

from .cms_permissions import IsStaff, ModelCMSPermissions
from .models import (
    Profil, Pengurus, Layanan,
    Berita, Agenda, Pesan, Tautan, Fasilitas, FotoGaleriFasilitas, Prestasi
)
from .serializers import (
    ProfilSerializer, KontakSerializer, PengurusSerializer,
    LayananSerializer, BeritaSerializer,
    AgendaSerializer, PesanSerializer,
    KelolaPesanSerializer, TautanSerializer,
    StaffTokenSerializer, FasilitasSerializer, FotoGaleriFasilitasSerializer,
    RingkasanPengurusSerializer, StafSerializer,
)


# Pagination: 6 berita per halaman
class BeritaPagination(PageNumberPagination):
    page_size = 6


# Maksimal 5 pesan per jam per IP
class PesanThrottle(SimpleRateThrottle):
    scope = "pesan"
    rate = "5/hour"

    def get_cache_key(self, request, view):
        return self.cache_format % {
            "scope": self.scope,
            "ident": self.get_ident(request)
        }


# Profil organisasi
class ProfilView(generics.RetrieveAPIView):
    queryset = Profil.objects.all()
    serializer_class = ProfilSerializer
    permission_classes = [AllowAny]

    def get_object(self):
        return generics.get_object_or_404(
            self.get_queryset(), pk=1
        )


class KontakView(ProfilView):
    serializer_class = KontakSerializer

    def get_object(self):
        return self.get_queryset().filter(pk=1).first() or Profil()


def unduh_brosur(request, sisi):
    if sisi not in ("depan", "belakang"):
        raise Http404
    profil = generics.get_object_or_404(Profil, pk=1)
    brosur = getattr(profil, f"brosur_{sisi}")
    if not brosur:
        raise Http404
    try:
        file_brosur = brosur.open("rb")
    except FileNotFoundError as error:
        raise Http404 from error
    return FileResponse(
        file_brosur, as_attachment=True, filename=PurePosixPath(brosur.name).name,
    )


# Daftar pengurus
class PengurusViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Pengurus.objects.filter(aktif=True)
    serializer_class = PengurusSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.query_params.get("direktori") == "1":
            return queryset.filter(kategori__in=Pengurus.Kategori.values).order_by(
                "-pimpinan", "urutan", "id"
            )
        return queryset


# Daftar dan detail program
class LayananViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Layanan.objects.filter(aktif=True)
    serializer_class = LayananSerializer
    permission_classes = [AllowAny]
    lookup_field = "slug"


# Berita publik
class BeritaViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Berita.objects.terbit()
    serializer_class = BeritaSerializer
    permission_classes = [AllowAny]
    pagination_class = BeritaPagination
    lookup_field = "slug"
    filter_backends = [filters.SearchFilter]
    search_fields = ["judul", "isi"]

    def get_queryset(self):
        return Berita.objects.terbit()


# Agenda kegiatan
class AgendaViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Agenda.objects.all()
    serializer_class = AgendaSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        zona_waktu = timezone.get_default_timezone()
        queryset = Agenda.objects.filter(diarsipkan=False).annotate(
            hari_kegiatan=Coalesce(TruncDate("waktu_mulai", tzinfo=zona_waktu), "tanggal")
        )
        urutan_jadwal = (F("hari_kegiatan").asc(nulls_last=True), "waktu_mulai", "id")
        if self.action != "list":
            return queryset

        waktu = self.request.query_params.get("waktu")
        sekarang = timezone.now()
        hari_ini = timezone.localdate(sekarang, timezone=zona_waktu)
        terjadwal = Q(status=Agenda.Status.TERJADWAL)
        mendatang = terjadwal & (
            Q(waktu_mulai__gte=sekarang) | Q(waktu_mulai__isnull=True, tanggal__gte=hari_ini)
        )

        if waktu == "beranda":
            return queryset.filter(
                mendatang
                | Q(status=Agenda.Status.BERLANGSUNG)
                | Q(status=Agenda.Status.TENTATIF, prioritas_beranda__isnull=False)
            ).order_by(F("prioritas_beranda").asc(nulls_last=True), *urutan_jadwal)

        if waktu == "akan-datang":
            return queryset.filter(mendatang).order_by(*urutan_jadwal)

        if waktu == "selesai":
            lewat = terjadwal & (
                Q(waktu_mulai__lt=sekarang) | Q(waktu_mulai__isnull=True, tanggal__lt=hari_ini)
            )
            return queryset.filter(lewat | Q(status=Agenda.Status.SELESAI)).order_by(
                F("hari_kegiatan").desc(nulls_last=True), "-waktu_mulai", "-id"
            )

        return queryset.order_by(*urutan_jadwal)


# Tautan terkait
class TautanViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Tautan.objects.all()
    serializer_class = TautanSerializer
    permission_classes = [AllowAny]


# Formulir kontak publik
class PesanViewSet(
    mixins.CreateModelMixin,
    viewsets.GenericViewSet
):
    queryset = Pesan.objects.all()
    serializer_class = PesanSerializer
    permission_classes = [AllowAny]
    throttle_classes = [PesanThrottle]


# Login pengurus
class StaffLoginThrottle(AnonRateThrottle):
    scope = "staff_login"
    rate = "10/min"


@method_decorator(never_cache, name="dispatch")
class StaffTokenView(ObtainAuthToken):
    serializer_class = StaffTokenSerializer
    permission_classes = [AllowAny]
    throttle_classes = [StaffLoginThrottle]


@method_decorator(never_cache, name="dispatch")
class SesiStafView(generics.RetrieveAPIView):
    serializer_class = StafSerializer
    permission_classes = [IsStaff]

    def get_object(self):
        return self.request.user


@method_decorator(never_cache, name="dispatch")
class LogoutStafView(APIView):
    permission_classes = [IsStaff]

    @extend_schema(request=None, responses={204: None})
    def post(self, request):
        request.auth.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@method_decorator(never_cache, name="dispatch")
class RingkasanPengurusView(generics.RetrieveAPIView):
    serializer_class = RingkasanPengurusSerializer
    permission_classes = [IsStaff]

    def get_object(self):
        user = self.request.user
        boleh_berita = user.has_perm("website.view_berita")
        boleh_pesan = user.has_perm("website.view_pesan")
        statistik = Berita.objects.aggregate(
            total_berita=Count("pk"),
            berita_terbit=Count("pk", filter=Q(status="terbit", tanggal_terbit__lte=timezone.now())),
            berita_draf=Count("pk", filter=Q(status="draf")),
        )
        return {
            **statistik,
            "total_prestasi": Prestasi.objects.filter(diarsipkan=False).count(),
            "total_agenda": Agenda.objects.filter(diarsipkan=False).count(),
            "total_personel": Pengurus.objects.filter(aktif=True, kategori__in=Pengurus.Kategori.values).count(),
            "total_program": Layanan.objects.filter(aktif=True).count(),
            "pesan_baru": Pesan.objects.filter(sudah_dibaca=False).count() if boleh_pesan else None,
            "berita_terbaru": Berita.objects.all()[:5] if boleh_berita else [],
            "pesan_terbaru": Pesan.objects.order_by("-waktu_kirim", "-pk")[:4] if boleh_pesan else [],
            "spmb": Profil.objects.filter(pk=1).first(),
        }


class KelolaPagination(PageNumberPagination):
    page_size = 10


# CRUD berita khusus staf
@method_decorator(never_cache, name="dispatch")
class KelolaBeritaViewSet(viewsets.ModelViewSet):
    queryset = Berita.objects.all()
    serializer_class = BeritaSerializer
    permission_classes = [IsStaff, ModelCMSPermissions]
    pagination_class = KelolaPagination
    filter_backends = [filters.SearchFilter]
    search_fields = ["judul", "ringkasan", "isi"]
    parser_classes = [
        JSONParser, MultiPartParser, FormParser
    ]

    def get_queryset(self):
        queryset = super().get_queryset()
        status_berita = self.request.query_params.get("status")
        if self.action == "list" and status_berita in ("terbit", "draf"):
            queryset = queryset.filter(status=status_berita)
        return queryset


# Membaca dan menandai pesan
@method_decorator(never_cache, name="dispatch")
class KelolaPesanViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet
):
    queryset = Pesan.objects.order_by("-waktu_kirim", "-pk")
    serializer_class = KelolaPesanSerializer
    permission_classes = [IsStaff, ModelCMSPermissions]
    pagination_class = KelolaPagination
    filter_backends = [filters.SearchFilter]
    search_fields = ["nama", "email", "subjek", "pesan"]
    http_method_names = [
        "get", "patch", "head", "options"
    ]

    def get_queryset(self):
        queryset = super().get_queryset()
        status_pesan = self.request.query_params.get("status")
        if self.action == "list" and status_pesan in ("baru", "dibaca"):
            queryset = queryset.filter(sudah_dibaca=status_pesan == "dibaca")
        return queryset


from .serializers import PrestasiSerializer


class PrestasiViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Prestasi.objects.filter(diarsipkan=False, terbit=True).order_by(
        F("tanggal").desc(nulls_last=True), "urutan", "-id"
    )
    serializer_class = PrestasiSerializer
    permission_classes = [AllowAny]


class FasilitasViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = Fasilitas.objects.filter(aktif=True)
    serializer_class = FasilitasSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        data = super().get_queryset()
        if self.request.query_params.get("beranda") == "1":
            return data.filter(tampil_beranda=True)
        return data

@method_decorator(never_cache, name="dispatch")
class FotoGaleriFasilitasViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = FotoGaleriFasilitas.objects.all()
    serializer_class = FotoGaleriFasilitasSerializer
    permission_classes = [AllowAny]
    pagination_class = None
