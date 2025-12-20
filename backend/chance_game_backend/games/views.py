from rest_framework import viewsets, permissions
from .models import BetLevel
from .serializers import BetLevelSerializer

class BetLevelViewSet(viewsets.ModelViewSet):
    queryset = BetLevel.objects.all()
    serializer_class = BetLevelSerializer
    
    def get_permissions(self):
        # Sadece adminler oluşturabilir, silebilir veya güncelleyebilir
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny()]