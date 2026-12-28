from rest_framework.permissions import BasePermission, DjangoModelPermissions


class IsStaff(BasePermission):
    message = "Akses hanya untuk staf aktif."

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.is_active and user.is_staff)


class IsSuperuser(IsStaff):
    def has_permission(self, request, view):
        return super().has_permission(request, view) and request.user.is_superuser


class ModelCMSPermissions(DjangoModelPermissions):
    perms_map = {
        **DjangoModelPermissions.perms_map,
        "GET": ["%(app_label)s.view_%(model_name)s"],
        "HEAD": ["%(app_label)s.view_%(model_name)s"],
        "PUT": ["%(app_label)s.change_%(model_name)s"],
        "PATCH": ["%(app_label)s.change_%(model_name)s"],
    }


class BagianProfilPermission(BasePermission):
    def has_permission(self, request, view):
        return request.user.has_perm(f"website.{view.izin_bagian}")
