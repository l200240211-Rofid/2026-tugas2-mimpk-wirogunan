POTRET_CMS_DIR = "potret-cms/"


def url_potret_cms(foto, request):
    if not foto or not foto.name.startswith(POTRET_CMS_DIR):
        return None
    return request.build_absolute_uri(foto.url) if request else foto.url
