
from rest_framework import serializers
from rest_framework.authtoken.serializers import AuthTokenSerializer
from rest_framework.exceptions import PermissionDenied
from django.utils import timezone
from .cms_serializers import CMSModelSerializer, FotoGaleriSerializer, KONTAK, SPMB

from .models import (
    Profil, Pengurus, Layanan,
    Berita, Agenda, Pesan, Tautan, Fasilitas
)
from .potret import url_potret_cms


class ProfilSerializer(serializers.ModelSerializer):
    foto_ketua_prm = serializers.SerializerMethodField()

    class Meta:
        model = Profil
        fields = "__all__"

    def get_foto_ketua_prm(self, instance) -> str | None:
        return url_potret_cms(instance.foto_ketua_prm, self.context.get("request"))


class KontakSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profil
        fields = KONTAK + SPMB + ("gambar_disembunyikan",)


class PengurusSerializer(serializers.ModelSerializer):
    foto = serializers.SerializerMethodField()

    class Meta:
        model = Pengurus
        fields = [
            "id", "nama", "jabatan", "periode", "foto", "urutan",
            "kategori", "pimpinan", "kepala_madrasah", "gelar",
        ]

    def get_foto(self, instance) -> str | None:
        return url_potret_cms(instance.foto, self.context.get("request"))


class LayananSerializer(serializers.ModelSerializer):
    class Meta:
        model = Layanan
        fields = "__all__"
        read_only_fields = ["slug"]


class BeritaSerializer(CMSModelSerializer):
    class Meta:
        model = Berita
        fields = "__all__"
        read_only_fields = ["slug"]


class AgendaSerializer(serializers.ModelSerializer):
    tanggal_pelaksanaan = serializers.DateField(read_only=True)
    tanggal_akhir = serializers.SerializerMethodField()
    kategori_label = serializers.CharField(source="get_kategori_display", read_only=True)
    status_label = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Agenda
        fields = [
            "id", "nama_kegiatan", "tanggal_pelaksanaan", "waktu_mulai", "periode",
            "kategori", "kategori_label", "status", "status_label", "ringkasan",
            "tempat", "keterangan",
            "tanggal_selesai", "tanggal_akhir", "waktu_selesai", "gambar",
        ]

    def get_tanggal_akhir(self, agenda) -> str | None:
        tanggal = timezone.localdate(agenda.waktu_selesai) if agenda.waktu_selesai else agenda.tanggal_selesai
        return tanggal.isoformat() if tanggal else None


class PesanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pesan
        fields = ["nama", "email", "subjek", "pesan"]

    def validate_pesan(self, value):
        value = value.strip()

        if len(value) < 20:
            raise serializers.ValidationError(
                "Pesan minimal 20 karakter."
            )

        return value


class KelolaPesanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pesan
        fields = "__all__"
        read_only_fields = [
            "id", "nama", "email",
            "subjek", "pesan", "waktu_kirim"
        ]


class TautanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tautan
        fields = "__all__"


class StaffTokenSerializer(AuthTokenSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)

        if not data["user"].is_active or not data["user"].is_staff:
            raise PermissionDenied(
                "Login hanya diperbolehkan untuk staf."
            )

        return data


class StafSerializer(serializers.Serializer):
    username = serializers.CharField(source="get_username")
    nama = serializers.CharField(source="get_full_name")
    is_superuser = serializers.BooleanField()
    izin = serializers.SerializerMethodField()

    def get_izin(self, user) -> list[str]:
        return sorted(user.get_all_permissions())

class BeritaTerbaruSerializer(serializers.ModelSerializer):
    class Meta:
        model = Berita
        fields = ["id", "judul", "status", "tanggal_terbit", "gambar_sampul"]


class PesanTerbaruSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pesan
        fields = ["id", "nama", "subjek", "waktu_kirim", "sudah_dibaca"]


class RingkasanPengurusSerializer(serializers.Serializer):
    total_berita = serializers.IntegerField()
    berita_terbit = serializers.IntegerField()
    berita_draf = serializers.IntegerField()
    total_prestasi = serializers.IntegerField()
    total_agenda = serializers.IntegerField()
    total_personel = serializers.IntegerField()
    total_program = serializers.IntegerField()
    pesan_baru = serializers.IntegerField(allow_null=True)
    spmb = KontakSerializer(allow_null=True)
    berita_terbaru = BeritaTerbaruSerializer(many=True)
    pesan_terbaru = PesanTerbaruSerializer(many=True)


from .models import Prestasi


class PrestasiSerializer(serializers.ModelSerializer):
    kategori_label = serializers.CharField(source="get_kategori_display", read_only=True)
    jenis_tanggal_label = serializers.CharField(source="get_jenis_tanggal_display", read_only=True)

    class Meta:
        model = Prestasi
        fields = [
            "id", "judul", "peringkat", "tingkat", "kategori", "kategori_label",
            "tanggal", "tanggal_selesai", "jenis_tanggal", "jenis_tanggal_label",
            "deskripsi", "gambar", "poster_publik", "sumber", "urutan",
        ]


class FasilitasSerializer(serializers.ModelSerializer):
    kategori_label = serializers.CharField(source="get_kategori_display", read_only=True)

    class Meta:
        model = Fasilitas
        fields = [
            "id", "nama", "slug", "gambar", "deskripsi",
            "jumlah", "kapasitas", "kelengkapan", "sumber", "urutan",
            "kategori", "kategori_label", "deskripsi_katalog", "gambar_disembunyikan",
        ]

class FotoGaleriFasilitasSerializer(FotoGaleriSerializer):
    pass
