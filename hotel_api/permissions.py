from rest_framework import permissions


class IsOwnerOrAdmin(permissions.BasePermission):
    """Владелец объекта или админ может его видеть/изменять."""

    def has_object_permission(self, request, view, obj):
        if request.user.is_staff:
            return True
        return getattr(obj, "user", None) == request.user


class CanNotDeleteOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method == "DELETE":
            return request.user.is_stuff
        return True


