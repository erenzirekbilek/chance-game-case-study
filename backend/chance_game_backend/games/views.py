from rest_framework import viewsets, permissions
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
    permission_classes = [IsAdminOrOwner]  # ← Bu kontrol et
    
    def perform_create(self, serializer):
        serializer.save(creator=self.request.user)
