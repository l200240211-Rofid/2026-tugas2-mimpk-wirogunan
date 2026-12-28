from django.contrib.auth.models import Group, Permission
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction

from website.models import Profil


class Command(BaseCommand):
    help = "Siapkan profil awal dan grup pengurus tanpa menimpa pengaturan yang sudah ada."

    @transaction.atomic
    def handle(self, *args, **options):
        _, profil_baru = Profil.objects.get_or_create(pk=1, defaults={
            "nama": "MI Muhammadiyah Program Khusus Wirogunan",
            "nama_singkat": "MIM PK Wirogunan",
            "jenis": "pendidikan",
            "tagline": "Islami, Cerdas, dan Mandiri",
            "organisasi_induk": "PRM Wirogunan",
            "alamat": "Kranggan Kulon, Wirogunan, Kartasura, Sukoharjo",
            "email": "mimpkwirogunan@gmail.com",
            "jam_layanan": "Senin–Kamis, 07.00–15.00 WIB",
        })
        if profil_baru:
            call_command("seed_berita", stdout=self.stdout)
        grup, dibuat = Group.objects.get_or_create(name="Pengurus Madrasah")
        if dibuat:
            codenames = [
                f"{aksi}_{model}"
                for model in ("berita", "prestasi", "agenda")
                for aksi in ("view", "add", "change", "delete")
            ] + ["kelola_spmb", "view_pesan", "change_pesan"]
            grup.permissions.set(Permission.objects.filter(
                content_type__app_label="website", codename__in=codenames,
            ))
        self.stdout.write(self.style.SUCCESS("Profil dan grup dasar CMS siap."))
