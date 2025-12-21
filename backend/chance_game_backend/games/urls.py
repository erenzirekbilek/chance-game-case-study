from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import RoomViewSet, BetLevelViewSet

# Sürdürülebilir yapı için Router kullanıyoruz
router = DefaultRouter()
router.register(r'rooms', RoomViewSet, basename='room')
router.register(r'bet-levels', BetLevelViewSet, basename='betlevel')

urlpatterns = [
    path('', include(router.urls)),
    
]