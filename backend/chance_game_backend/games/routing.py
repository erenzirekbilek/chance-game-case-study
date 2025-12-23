from django.urls import re_path
from .consumers import GameConsumer


print("🔵 games.routing.py yüklendi!")  # ⭐ Bu görünmeli

websocket_urlpatterns = [
    re_path(r'^ws/game/(?P<room_id>[\w-]+)/$', GameConsumer.as_asgi()),
]

print(f"✅ websocket_urlpatterns: {websocket_urlpatterns}")  # ⭐ Bu de görünmeli
