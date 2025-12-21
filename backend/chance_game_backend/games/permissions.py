from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsAdminOrOwner(BasePermission):
    """
    - Okuma işlemleri herkese açık
    - Oda oluşturmayı login olan herkes yapabilir
    - Güncelle / sil: admin veya oda sahibi
    """

    def has_permission(self, request, view):
        # GET, LIST
        if request.method in SAFE_METHODS:
            return True

        # CREATE (POST) → login olan herkes
        if request.method == 'POST':
            return request.user and request.user.is_authenticated

        return True

    def has_object_permission(self, request, view, obj):
        # Okuma
        if request.method in SAFE_METHODS:
            return True

        # Admin
        if request.user and request.user.is_staff:
            return True

        # Owner
        return obj.creator == request.user
