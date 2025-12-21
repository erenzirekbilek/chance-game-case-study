# permissions.py
from rest_framework import permissions

class IsAdminRole(permissions.BasePermission):
    """
    Sadece role="admin" olan kullanıcılar izinli.
    """
    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            getattr(request.user, 'role', '').lower() == 'admin'
        )
