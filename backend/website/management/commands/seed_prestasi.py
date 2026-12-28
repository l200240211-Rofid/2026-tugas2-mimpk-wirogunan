
from importlib import import_module

from django.core.management.base import BaseCommand
from django.db import transaction

from website.models import Prestasi


class Command(BaseCommand):
    help = "Mengarsipkan prestasi Al-Kautsar dan memasukkan prestasi MIM PK Wirogunan."

    @transaction.atomic
    def handle(self, *args, **options):
        # Gunakan data awal yang sama dengan migrasi, termasuk saat seed diulang.
        data_awal = import_module("website.migrations.0009_seed_prestasi_wirogunan")
        dibuat, diarsipkan = data_awal.isi_prestasi(Prestasi.objects)

        self.stdout.write(self.style.SUCCESS(
            f"Prestasi ditambahkan: {dibuat}. Prestasi lama diarsipkan: {diarsipkan}."
        ))
