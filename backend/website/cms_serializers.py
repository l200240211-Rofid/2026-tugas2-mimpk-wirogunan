from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import models, transaction
from django.utils import timezone
from rest_framework import serializers
from rest_framework.fields import empty
from rest_framework.authtoken.models import Token

from .models import Agenda, Fasilitas, FotoGaleriFasilitas, HeroSlide, JabatanOrganisasi, Layanan, Pengurus, Prestasi, Profil, Tautan
from .potret import POTRET_CMS_DIR, url_potret_cms


KONTAK = (
    "alamat", "lokasi_singkat", "email", "jam_layanan", "telepon", "whatsapp",
    "instagram", "facebook", "tiktok", "youtube", "peta_putra", "peta_putri", "foto_putra", "foto_putri",
)
SPMB = (
    "tahun_spmb", "judul_spmb", "deskripsi_spmb", "tanggal_buka_spmb", "status_spmb", "catatan_spmb",
    "brosur_depan", "brosur_belakang", "petugas_spmb_1", "whatsapp_spmb_1", "petugas_spmb_2", "whatsapp_spmb_2",
)
WEBSITE = (
    "logo", "favicon", "judul_website", "meta_deskripsi", "deskripsi_footer",
    "copyright_footer", "disclaimer_tambahan", "akreditasi", "bukti_akreditasi",
)
PROFIL = (
    "nama", "nama_singkat", "jenis", "organisasi_induk", "tagline", "tahun_berdiri", "tentang",
    "sejarah", "visi", "misi", "selayang_nama", "selayang_deskripsi", "foto_selayang", "gambar_utama",
    "sambutan_kepala", "sambutan_prm", "nama_ketua_prm", "foto_ketua_prm",
    "statistik_1_label", "statistik_1_nilai", "statistik_2_label",
    "statistik_2_nilai", "statistik_3_label", "statistik_3_nilai", "statistik_4_label", "statistik_4_nilai",
)


class GambarCMSField(serializers.ImageField):
    def __init__(self, **kwargs):
        kwargs.setdefault("allow_null", True)
        super().__init__(**kwargs)

    def to_internal_value(self, data):
        if getattr(data, "size", 0) > 12 * 1024 * 1024:
            raise serializers.ValidationError("Ukuran gambar maksimal 12 MB.")
        gambar = super().to_internal_value(data)
        tipe = {
            "JPEG": {".jpg", ".jpeg"}, "PNG": {".png"}, "WEBP": {".webp"}, "GIF": {".gif"},
            "ICO": {".ico"}, "AVIF": {".avif"},
        }
        from pathlib import Path
        if Path(gambar.name).suffix.lower() not in tipe.get(gambar.image.format, set()):
            raise serializers.ValidationError("Gunakan gambar JPG, PNG, WebP, GIF, AVIF, atau ICO dengan ekstensi yang sesuai.")
        return gambar


class URLPublikField(serializers.URLField):
    def to_internal_value(self, data):
        value = super().to_internal_value(data)
        if value and not value.lower().startswith(("https://", "http://")):
            raise serializers.ValidationError("Gunakan tautan http:// atau https://.")
        return value


class BooleanCMSField(serializers.BooleanField):
    default_empty_html = empty


class CMSModelSerializer(serializers.ModelSerializer):
    serializer_field_mapping = {
        **serializers.ModelSerializer.serializer_field_mapping,
        models.ImageField: GambarCMSField,
        models.URLField: URLPublikField,
        models.BooleanField: BooleanCMSField,
    }

    fallback_fields = ()
    fallback_columns = {}

    def nilai(self, attrs, field, default=None):
        return attrs.get(field, getattr(self.instance, field, default))

    def prepare_images(self, data, instance=None):
        tracked = self.fallback_fields if instance is None else set(self.fallback_fields) & data.keys()
        if tracked:
            hidden = set(instance.gambar_disembunyikan if instance else ())
            for field in set(tracked) & data.keys():
                if data[field] is None:
                    hidden.add(field)
                else:
                    hidden.discard(field)
            data["gambar_disembunyikan"] = sorted(hidden)
        for field, serializer_field in self.fields.items():
            if isinstance(serializer_field, GambarCMSField) and field in data and data[field] is None:
                data[field] = ""
                if field in self.fallback_columns:
                    data[self.fallback_columns[field]] = ""

    def create(self, validated_data):
        self.prepare_images(validated_data)
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if set(self.fallback_fields) & validated_data.keys():
            with transaction.atomic(using=instance._state.db):
                current = type(instance)._base_manager.using(instance._state.db).select_for_update().get(pk=instance.pk)
                self.prepare_images(validated_data, current)
                return super().update(current, validated_data)
        self.prepare_images(validated_data)
        return super().update(instance, validated_data)


class PotretCMSSerializer(CMSModelSerializer):
    kolom_potret = "foto"

    def simpan_potret(self, data):
        upload = data.get(self.kolom_potret)
        if upload is not None:
            model = self.Meta.model._meta
            field = model.get_field(self.kolom_potret)
            nama = field.storage.generate_filename(f"{POTRET_CMS_DIR}{model.model_name}/{upload.name}")
            data[self.kolom_potret] = field.storage.save(nama, upload, max_length=field.max_length)

    def create(self, validated_data):
        self.simpan_potret(validated_data)
        return super().create(validated_data)

    def update(self, instance, validated_data):
        self.simpan_potret(validated_data)
        return super().update(instance, validated_data)


class EditProfilSerializer(PotretCMSSerializer):
    kolom_potret = "foto_ketua_prm"
    fallback_fields = ("foto_selayang", "gambar_utama")

    class Meta:
        model = Profil
        fields = PROFIL + ("gambar_disembunyikan", "selayang_foto")
        extra_kwargs = {"foto_ketua_prm": {"allow_null": True}}

    def validate_tahun_berdiri(self, value):
        if value is not None and not 1 <= value <= timezone.localdate().year:
            raise serializers.ValidationError("Masukkan tahun berdiri yang valid.")
        return value


class EditKontakSerializer(CMSModelSerializer):
    fallback_fields = ('foto_putra', 'foto_putri')
    class Meta:
        model = Profil
        fields = KONTAK + ("gambar_disembunyikan",)


class EditSPMBSerializer(CMSModelSerializer):
    fallback_fields = ('brosur_depan', 'brosur_belakang')
    class Meta:
        model = Profil
        fields = SPMB + ("gambar_disembunyikan",)
        extra_kwargs = {field: {"allow_blank": True} for field in ("whatsapp_spmb_1", "whatsapp_spmb_2")}


class EditWebsiteSerializer(CMSModelSerializer):
    fallback_fields = ('logo', 'favicon')
    class Meta:
        model = Profil
        fields = WEBSITE + ("gambar_disembunyikan",)

    def validate(self, attrs):
        if self.nilai(attrs, "akreditasi") and not self.nilai(attrs, "bukti_akreditasi"):
            raise serializers.ValidationError({"bukti_akreditasi": "Sertakan tautan bukti resmi akreditasi."})
        return attrs


class EditPersonelSerializer(PotretCMSSerializer):
    class Meta:
        model = Pengurus
        fields = ["id", "nama", "gelar", "jabatan", "kategori", "periode", "foto", "aktif", "urutan", "pimpinan"]
        extra_kwargs = {"foto": {"allow_null": True}}

    def validate(self, attrs):
        kepala = self.nilai(attrs, "kategori") == Pengurus.Kategori.KEPALA
        if kepala:
            attrs["pimpinan"] = True
        if kepala and self.nilai(attrs, "aktif", True):
            data = Pengurus.objects.filter(aktif=True, kepala_madrasah=True)
            if self.instance:
                data = data.exclude(pk=self.instance.pk)
            if data.exists():
                raise serializers.ValidationError({"kategori": "Nonaktifkan kepala madrasah sebelumnya terlebih dahulu."})
        attrs["kepala_madrasah"] = kepala
        return attrs


class StrukturPublikSerializer(serializers.ModelSerializer):
    nama_pengurus = serializers.SerializerMethodField()
    foto = serializers.SerializerMethodField()

    class Meta:
        model = JabatanOrganisasi
        fields = ["id", "nama", "nama_pengurus", "atasan", "posisi", "foto"]

    def get_nama_pengurus(self, instance) -> str:
        if instance.pengurus and instance.pengurus.aktif:
            return f"{instance.pengurus.nama}, {instance.pengurus.gelar}" if instance.pengurus.gelar else instance.pengurus.nama
        return instance.nama_tampil

    def get_foto(self, instance) -> str | None:
        if "foto" in instance.gambar_disembunyikan and not instance.foto:
            return None
        request = self.context.get("request")
        pengurus = instance.pengurus
        return url_potret_cms(instance.foto, request) or (
            url_potret_cms(pengurus.foto, request) if pengurus and pengurus.aktif else None
        )


class EditStrukturSerializer(PotretCMSSerializer):
    fallback_fields = ("foto",)
    foto_personel = serializers.SerializerMethodField()

    def get_foto_personel(self, instance) -> str | None:
        user = instance.pengurus
        if user and user.aktif and "foto" not in instance.gambar_disembunyikan:
            return url_potret_cms(user.foto, self.context.get("request"))
        return None

    class Meta:
        model = JabatanOrganisasi
        fields = ["id", "nama", "pengurus", "nama_tampil", "foto", "foto_personel", "atasan", "urutan", "aktif"]
        extra_kwargs = {"foto": {"allow_null": True}}

    def cek_siklus(self, atasan, data):
        ditemukan = {self.instance.pk} if self.instance else set()
        current = atasan.pk if atasan else None
        while current is not None:
            if current in ditemukan:
                raise serializers.ValidationError({"atasan": "Hubungan jabatan tidak boleh membentuk lingkaran."})
            ditemukan.add(current)
            current = data.get(current)

    @transaction.atomic
    def update(self, instance, validated_data):
        if "atasan" in validated_data:
            data = dict(JabatanOrganisasi.objects.order_by("pk").select_for_update().values_list("pk", "atasan_id"))
            self.cek_siklus(validated_data["atasan"], data)
        return super().update(instance, validated_data)


class EditProgramSerializer(CMSModelSerializer):
    fallback_fields = ('gambar',)
    class Meta:
        model = Layanan
        fields = ["id", "nama", "slug", "ringkasan", "deskripsi", "gambar", "urutan", "kategori", "ikon", "unggulan", "aktif", "gambar_disembunyikan"]
        read_only_fields = ["slug"]


class EditFasilitasSerializer(CMSModelSerializer):
    fallback_fields = ('gambar',)
    class Meta:
        model = Fasilitas
        fields = [
            "id", "nama", "slug", "gambar", "deskripsi", "kategori", "deskripsi_katalog", "jumlah",
            "kapasitas", "kelengkapan", "sumber", "urutan", "aktif", "tampil_beranda",
            "gambar_disembunyikan",
        ]
        read_only_fields = ["slug"]


class FotoGaleriSerializer(CMSModelSerializer):
    url_media = serializers.SerializerMethodField()

    class Meta:
        model = FotoGaleriFasilitas
        fields = ["id", "slug", "caption", "gambar", "url_media", "file_publik", "ilustrasi", "urutan"]
        read_only_fields = ["file_publik"]

    def get_url_media(self, instance) -> str | None:
        return instance.gambar.url if instance.gambar else None


class EditGaleriSerializer(FotoGaleriSerializer):
    fallback_columns = {"gambar": "file_publik"}


class EditPrestasiSerializer(CMSModelSerializer):
    fallback_columns = {"gambar": "poster_publik"}

    class Meta:
        model = Prestasi
        fields = [
            "id", "judul", "peserta", "kelas", "kompetisi", "peringkat", "tingkat", "kategori", "tanggal",
            "tanggal_selesai", "jenis_tanggal", "deskripsi", "gambar", "poster_publik", "sumber", "urutan",
            "terbit", "diarsipkan",
        ]
        read_only_fields = ["poster_publik"]

    def validate(self, attrs):
        selesai = self.nilai(attrs, "tanggal_selesai")
        mulai = self.nilai(attrs, "tanggal")
        jenis = self.nilai(attrs, "jenis_tanggal", Prestasi.JenisTanggal.LOMBA)
        if selesai and (jenis != Prestasi.JenisTanggal.LOMBA or not mulai or selesai < mulai):
            raise serializers.ValidationError({"tanggal_selesai": "Tanggal selesai harus sama dengan atau setelah tanggal lomba."})
        return attrs


class EditAgendaSerializer(CMSModelSerializer):
    class Meta:
        model = Agenda
        fields = [
            "id", "nama_kegiatan", "tanggal", "tanggal_selesai", "waktu_mulai", "waktu_selesai", "tempat",
            "kategori", "status", "ringkasan", "keterangan", "periode", "gambar", "prioritas_beranda", "diarsipkan",
        ]

    def validate(self, attrs):
        waktu = self.nilai(attrs, "waktu_mulai")
        waktu_selesai = self.nilai(attrs, "waktu_selesai")
        mulai = timezone.localdate(waktu) if waktu else self.nilai(attrs, "tanggal")
        selesai = self.nilai(attrs, "tanggal_selesai")
        if self.nilai(attrs, "status", Agenda.Status.TERJADWAL) == Agenda.Status.TERJADWAL and not mulai:
            raise serializers.ValidationError({"tanggal": "Agenda mendatang memerlukan tanggal atau waktu mulai."})
        if selesai and (not mulai or selesai < mulai):
            raise serializers.ValidationError({"tanggal_selesai": "Tanggal selesai mendahului tanggal mulai."})
        if waktu_selesai and (not waktu or waktu_selesai < waktu):
            raise serializers.ValidationError({"waktu_selesai": "Waktu selesai mendahului waktu mulai."})
        return attrs


class EditTautanSerializer(CMSModelSerializer):
    class Meta:
        model = Tautan
        fields = ["id", "nama", "url", "urutan"]


class HeroSerializer(CMSModelSerializer):
    fallback_columns = {"gambar": "file_publik"}

    class Meta:
        model = HeroSlide
        fields = ["id", "gambar", "file_publik", "judul", "subtitle", "urutan", "aktif"]
        read_only_fields = ["file_publik"]

    def validate(self, attrs):
        if self.instance is None and not attrs.get("gambar"):
            raise serializers.ValidationError({"gambar": "Unggah foto untuk slide ini."})
        return attrs


User = get_user_model()


class AkunSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "is_staff", "is_superuser"]
        read_only_fields = ["is_staff", "is_superuser"]


def periksa_sandi(password, user):
    try:
        validate_password(password, user=user)
    except DjangoValidationError as error:
        raise serializers.ValidationError({"password": error.messages}) from error


class UbahSandiSerializer(serializers.Serializer):
    password_lama = serializers.CharField(write_only=True, trim_whitespace=False, max_length=128)
    password = serializers.CharField(write_only=True, trim_whitespace=False, max_length=128)

    def validate(self, attrs):
        user = self.context["request"].user
        if not user.check_password(attrs["password_lama"]):
            raise serializers.ValidationError({"password_lama": "Kata sandi lama tidak benar."})
        if attrs["password"] == attrs["password_lama"]:
            raise serializers.ValidationError({"password": "Gunakan kata sandi yang berbeda."})
        periksa_sandi(attrs["password"], user)
        return attrs

    @transaction.atomic
    def save(self):
        user = self.context["request"].user
        user = User.objects.select_for_update().get(pk=user.pk)
        if not user.check_password(self.validated_data["password_lama"]):
            raise serializers.ValidationError({"password_lama": "Kata sandi lama tidak benar."})
        user.set_password(self.validated_data["password"])
        user.save(update_fields=["password"])
        Token.objects.filter(user=user).delete()


class PenggunaSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, trim_whitespace=False, max_length=128)

    class Meta:
        model = User
        fields = [
            "id", "username", "first_name", "last_name", "email", "is_active", "is_staff", "is_superuser",
            "groups", "user_permissions", "password",
        ]
        read_only_fields = ["is_staff", "is_superuser"]

    def validate(self, attrs):
        password = attrs.get("password")
        if self.instance is None and not password:
            raise serializers.ValidationError({"password": "Tentukan kata sandi awal."})
        if password:
            calon = User(**{name: attrs.get(name, getattr(self.instance, name, "")) for name in (
                "username", "email", "first_name", "last_name",
            )})
            periksa_sandi(password, calon)
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        password = validated_data.pop("password")
        groups = validated_data.pop("groups", [])
        permissions = validated_data.pop("user_permissions", [])
        user = User.objects.create_user(password=password, is_staff=True, **validated_data)
        user.groups.set(groups)
        user.user_permissions.set(permissions)
        return user

    @transaction.atomic
    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        user = super().update(instance, validated_data)
        if password:
            user.set_password(password)
            user.save(update_fields=["password"])
        if password or not user.is_active:
            Token.objects.filter(user=user).delete()
        return user


class GrupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = ["id", "name", "permissions"]


class IzinSerializer(serializers.ModelSerializer):
    aplikasi = serializers.CharField(source="content_type.app_label")

    class Meta:
        model = Permission
        fields = ["id", "name", "codename", "aplikasi"]
