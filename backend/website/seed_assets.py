from django.conf import settings


def direktori_aset_awal():
    aset = settings.BASE_DIR / "seed-assets"
    return aset if aset.is_dir() else settings.BASE_DIR.parent / "frontend" / "public"
