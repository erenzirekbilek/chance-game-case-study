from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from .models import BetLevel, Room
from .serializers import BetLevelSerializer, RoomSerializer
from .permissions import IsAdminOrOwner


class BetLevelViewSet(viewsets.ModelViewSet):
    queryset = BetLevel.objects.all()
    serializer_class = BetLevelSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny()]


class RoomViewSet(viewsets.ModelViewSet):
    queryset = Room.objects.all()
    serializer_class = RoomSerializer
    
    def get_permissions(self):
        """
        Action'a göre permission belirle
        """
        if self.action == 'create':
            # Oda oluştur: Authenticated user
            return [permissions.IsAuthenticated()]
        elif self.action == 'join':
            # Odaya katıl: Authenticated user
            return [permissions.IsAuthenticated()]
        elif self.action in ['update', 'partial_update', 'destroy']:
            # Güncelle/Sil: Admin veya creator
            return [IsAdminOrOwner()]
        else:
            # List/Retrieve: Herkese açık
            return [permissions.AllowAny()]
   
    def perform_create(self, serializer):
        """Oda oluştururken current user'ı creator olarak set et"""
        serializer.save(creator=self.request.user)

    @action(detail=True, methods=['post'])
    def join(self, request, pk=None):
        """
        Odaya katılma endpoint'i
        POST /api/games/rooms/{id}/join/
        """
        try:
            room = self.get_object()
        except Room.DoesNotExist:
            return Response(
                {"error": "Oda bulunamadı"},
                status=status.HTTP_404_NOT_FOUND
            )

        user = request.user

        # Authentication kontrol
        if not user.is_authenticated:
            return Response(
                {"error": "Giriş yapmalısınız"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # Oda dolu mu kontrol et
        if room.users.count() >= room.max_players:
            return Response(
                {"error": "Oda dolu"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # User zaten odada mı?
        if room.users.filter(id=user.id).exists():
            return Response(
                {"error": "Zaten odadasınız"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Odaya ekle
        room.users.add(user)

        return Response(
            {
                "status": "joined",
                "message": "Odaya başarıyla katıldınız",
                "room_id": room.id,
                "room_name": room.name,
                "players": list(room.users.values_list('username', flat=True))
            },
            status=status.HTTP_200_OK
        )