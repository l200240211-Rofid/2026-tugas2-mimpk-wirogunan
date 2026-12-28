from django.contrib.auth.models import Group, Permission
from django.db.models.deletion import ProtectedError
from django.db.models import BooleanField
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from drf_spectacular.utils import extend_schema
from rest_framework import filters, generics, serializers, status, viewsets
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from . import cms_serializers as schema
from .cms_permissions import BagianProfilPermission, IsStaff, IsSuperuser, ModelCMSPermissions
from .models import Agenda, Fasilitas, FotoGaleriFasilitas, HeroSlide, JabatanOrganisasi, Layanan, Pengurus, Prestasi, Profil, Tautan
from .views import KelolaPagination


@method_decorator(never_cache, name="dispatch")
class CMSViewSet(viewsets.ModelViewSet):
    permission_classes = [IsStaff, ModelCMSPermissions]
    pagination_class = KelolaPagination
    filter_backends = [filters.SearchFilter]
    filter_fields = ()

    def get_queryset(self):
        query = super().get_queryset()
        if self.action == "list":
            for field in self.filter_fields:
                value = self.request.query_params.get(field)
                if value:
                    if isinstance(query.model._meta.get_field(field), BooleanField):
                        if value not in ("true", "false"):
                            continue
                        value = value == "true"
                    query = query.filter(**{field: value})
        return query

    def filter_queryset(self, queryset):
        return super().filter_queryset(queryset) if self.action == "list" else queryset

    def perform_destroy(self, instance):
        try:
            super().perform_destroy(instance)
        except ProtectedError as error:
            raise serializers.ValidationError({"detail": "Pindahkan jabatan bawahan sebelum menghapus jabatan ini."}) from error


class StrukturCMS(CMSViewSet):
    queryset = JabatanOrganisasi.objects.all()
    serializer_class = schema.EditStrukturSerializer
    search_fields = ("nama", "nama_tampil", "pengurus__nama")
    filter_fields = ("aktif",)


class PersonelCMS(CMSViewSet):
    queryset = Pengurus.objects.all()
    serializer_class = schema.EditPersonelSerializer
    search_fields = ("nama", "gelar", "jabatan")
    filter_fields = ("kategori", "aktif")


class ProgramCMS(CMSViewSet):
    queryset = Layanan.objects.all()
    serializer_class = schema.EditProgramSerializer
    search_fields = ("nama", "ringkasan", "slug")
    filter_fields = ("kategori", "aktif")


class FasilitasCMS(CMSViewSet):
    queryset = Fasilitas.objects.all()
    serializer_class = schema.EditFasilitasSerializer
    search_fields = ("nama", "deskripsi")
    filter_fields = ("kategori", "aktif")


class GaleriCMS(CMSViewSet):
    queryset = FotoGaleriFasilitas.objects.all()
    serializer_class = schema.EditGaleriSerializer
    search_fields = ("caption", "slug")


class PrestasiCMS(CMSViewSet):
    queryset = Prestasi.objects.all()
    serializer_class = schema.EditPrestasiSerializer
    search_fields = ("judul", "peringkat", "peserta", "kompetisi")
    filter_fields = ("kategori", "terbit")


class AgendaCMS(CMSViewSet):
    queryset = Agenda.objects.all()
    serializer_class = schema.EditAgendaSerializer
    search_fields = ("nama_kegiatan", "tempat", "ringkasan")
    filter_fields = ("kategori", "status")


class TautanCMS(CMSViewSet):
    queryset = Tautan.objects.all()
    serializer_class = schema.EditTautanSerializer
    search_fields = ("nama", "url")


class HeroCMS(CMSViewSet):
    queryset = HeroSlide.objects.all()
    serializer_class = schema.HeroSerializer
    search_fields = ("judul", "subtitle")
    filter_fields = ("aktif",)


class StrukturPublik(generics.ListAPIView):
    queryset = JabatanOrganisasi.objects.filter(aktif=True).select_related("pengurus")
    serializer_class = schema.StrukturPublikSerializer
    permission_classes = [AllowAny]


class HeroPublik(generics.ListAPIView):
    queryset = HeroSlide.objects.filter(aktif=True).exclude(gambar="", file_publik="")
    serializer_class = schema.HeroSerializer
    permission_classes = [AllowAny]


@method_decorator(never_cache, name="dispatch")
class ProfilCMS(generics.RetrieveUpdateAPIView):
    queryset = Profil.objects.all()
    serializer_class = schema.EditProfilSerializer
    permission_classes = [IsStaff, ModelCMSPermissions]

    def get_object(self):
        return self.get_queryset().filter(pk=1).first() or Profil(
            nama="MI Muhammadiyah Program Khusus Wirogunan", nama_singkat="MIM PK Wirogunan", jenis="pendidikan",
        )


class BagianProfilCMS(ProfilCMS):
    permission_classes = [IsStaff, BagianProfilPermission]


class KontakCMS(BagianProfilCMS):
    izin_bagian = "kelola_kontak"
    serializer_class = schema.EditKontakSerializer


class SPMBCMS(BagianProfilCMS):
    izin_bagian = "kelola_spmb"
    serializer_class = schema.EditSPMBSerializer


class PengaturanCMS(BagianProfilCMS):
    izin_bagian = "kelola_website"
    serializer_class = schema.EditWebsiteSerializer


@method_decorator(never_cache, name="dispatch")
class AkunCMS(generics.RetrieveUpdateAPIView):
    serializer_class = schema.AkunSerializer
    permission_classes = [IsStaff]

    def get_object(self):
        return self.request.user


@method_decorator(never_cache, name="dispatch")
class UbahSandiCMS(generics.GenericAPIView):
    serializer_class = schema.UbahSandiSerializer
    permission_classes = [IsStaff]

    @extend_schema(responses={204: None})
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(status=status.HTTP_204_NO_CONTENT)


class PenggunaCMS(CMSViewSet):
    queryset = schema.User.objects.prefetch_related("groups", "user_permissions").order_by("username")
    serializer_class = schema.PenggunaSerializer
    permission_classes = [IsSuperuser]
    search_fields = ("username", "first_name", "last_name", "email")
    filter_fields = ("is_active",)
    http_method_names = ["get", "post", "patch", "head", "options"]

    def perform_update(self, serializer):
        if serializer.instance.is_superuser:
            raise serializers.ValidationError({"detail": "Akun superuser dikelola melalui halaman Pengaturan Akun masing-masing."})
        serializer.save()


class GrupCMS(CMSViewSet):
    queryset = Group.objects.prefetch_related("permissions").order_by("name")
    serializer_class = schema.GrupSerializer
    permission_classes = [IsSuperuser]
    search_fields = ("name",)


class DaftarIzinCMS(generics.ListAPIView):
    queryset = Permission.objects.select_related("content_type").order_by("content_type__app_label", "codename")
    serializer_class = schema.IzinSerializer
    permission_classes = [IsSuperuser]


class PilihanSerializer(serializers.Serializer):
    struktur = serializers.ListField(child=serializers.DictField())
    pengurus = serializers.ListField(child=serializers.DictField())
    grup = serializers.ListField(child=serializers.DictField())
    izin = schema.IzinSerializer(many=True)


@method_decorator(never_cache, name="dispatch")
class PilihanCMS(generics.RetrieveAPIView):
    serializer_class = PilihanSerializer
    permission_classes = [IsStaff]

    def get_object(self):
        user = self.request.user
        struktur = user.has_perm("website.view_jabatanorganisasi")
        return {
            "struktur": list(JabatanOrganisasi.objects.values("id", "nama")) if struktur else [],
            "pengurus": list(Pengurus.objects.values("id", "nama")) if struktur else [],
            "grup": list(Group.objects.order_by("name").values("id", "name")) if user.is_superuser else [],
            "izin": DaftarIzinCMS.queryset.all() if user.is_superuser else [],
        }
