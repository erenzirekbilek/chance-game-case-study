from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BetLevelViewSet

# Sürdürülebilir yapı için Router kullanıyoruz
router = DefaultRouter()
router.register(r'bet-levels', BetLevelViewSet)

urlpatterns = [
    path('', include(router.urls)),
]