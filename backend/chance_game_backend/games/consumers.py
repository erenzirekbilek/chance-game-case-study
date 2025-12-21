import json
import random
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async

# ============================================
# Global Room State (In-Memory)
# ============================================
ROOMS = {}

class GameConsumer(AsyncWebsocketConsumer):
    """
    WebSocket Consumer: ws://127.0.0.1:8000/ws/game/{room_id}/
    """

    async def connect(self):
        self.room_id = self.scope["url_route"]["kwargs"]["room_id"]
        self.group_name = f"game_{self.room_id}"
        self.user = self.scope["user"]

        # Group'a katıl
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

        print(f"✅ User {self.user.username} connected to room {self.room_id}")

        # ===== Room State'i Initialize Et =====
        if self.room_id not in ROOMS:
            ROOMS[self.room_id] = {
                "players": {},  # {user_id: username}
                "secret_number": random.randint(1, 100),
                "turn": None,
                "started": False,
                "bets": {},  # {user_id: bet_amount}
                "status": "waiting"
            }

        room = ROOMS[self.room_id]

        # User zaten oyunda mı? (Hafıza)
        if self.user.id not in room["players"]:
            room["players"][self.user.id] = self.user.username

        # Tüm oyunculara katılım bildir
        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "broadcast_message",
                "data": {
                    "type": "player_joined",
                    "username": self.user.username,
                    "total_players": len(room["players"]),
                    "max_players": 2
                }
            }
        )

        # ===== 2 Oyuncu Varsa Oyun Başla =====
        if len(room["players"]) == 2 and not room["started"]:
            room["started"] = True
            room["turn"] = random.choice(list(room["players"].keys()))
            room["status"] = "playing"

            for player_id in room["players"]:
                room["bets"][player_id] = 100

            await self.channel_layer.group_send(
                self.group_name,
                {
                    "type": "broadcast_message",
                    "data": {
                        "type": "game_start",
                        "message": "🎮 Oyun başladı!",
                        "turn": room["turn"],
                        "players": room["players"],
                        "bets": room["bets"],
                        "secret_number": None
                    }
                }
            )

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({"type": "error", "message": "Geçersiz JSON"}))
            return

        room = ROOMS.get(self.room_id)
        if not room or not room["started"]:
            await self.send(text_data=json.dumps({"type": "error", "message": "Oyun başlamadı"}))
            return

        if room["turn"] != self.user.id:
            await self.send(text_data=json.dumps({"type": "error", "message": "Sırası değil!"}))
            return

        guess = data.get("guess")
        secret = room["secret_number"]

        correct = False
        if guess == "higher" and secret > 50:
            correct = True
        elif guess == "lower" and secret < 50:
            correct = True

        if correct:
            await self.finish_game(room, self.user.id)
        else:
            players_list = list(room["players"].keys())
            next_turn = players_list[1] if players_list[0] == self.user.id else players_list[0]
            room["turn"] = next_turn

            await self.channel_layer.group_send(
                self.group_name,
                {
                    "type": "broadcast_message",
                    "data": {
                        "type": "guess_result",
                        "username": self.user.username,
                        "guess": guess,
                        "correct": False,
                        "next_turn": next_turn,
                        "next_turn_username": room["players"][next_turn]
                    }
                }
            )

    async def finish_game(self, room, winner_id):
        loser_id = [p for p in room["players"] if p != winner_id][0]
        bet_amount = room["bets"].get(winner_id, 100)

        await self.update_balances(winner_id, loser_id, bet_amount)

        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "broadcast_message",
                "data": {
                    "type": "game_over",
                    "winner_id": winner_id,
                    "winner_username": room["players"][winner_id],
                    "secret_number": room["secret_number"],
                    "prize": bet_amount * 2
                }
            }
        )

        room["status"] = "finished"
        if self.room_id in ROOMS:
            del ROOMS[self.room_id]

    @database_sync_to_async
    def update_balances(self, winner_id, loser_id, bet_amount):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        try:
            winner = User.objects.get(id=winner_id)
            loser = User.objects.get(id=loser_id)
            winner.coin += bet_amount * 2
            loser.coin -= bet_amount
            winner.save()
            loser.save()
            print(f"💰 {winner.username} +{bet_amount * 2}, {loser.username} -{bet_amount}")
        except Exception as e:
            print(f"Bakiye güncelleme hatası: {e}")

    async def broadcast_message(self, event):
        await self.send(text_data=json.dumps(event["data"]))

    async def disconnect(self, close_code):
        """
        Oyuncu ayrıldığında hem ROOMS sözlüğünden hem Veritabanından siler.
        """
        # 1. Veritabanından (Room.users) kullanıcıyı çıkar
        await self.remove_user_from_room_db()

        room = ROOMS.get(self.room_id)
        if room and self.user.id in room["players"]:
            del room["players"][self.user.id]

            if room["started"]:
                await self.channel_layer.group_send(
                    self.group_name,
                    {
                        "type": "broadcast_message",
                        "data": {
                            "type": "player_disconnected",
                            "username": self.user.username,
                            "message": f"{self.user.username} oyundan ayrıldı!"
                        }
                    }
                )

            if len(room["players"]) == 0:
                if self.room_id in ROOMS:
                    del ROOMS[self.room_id]

        await self.channel_layer.group_discard(self.group_name, self.channel_name)
        print(f"❌ User {self.user.username} disconnected from room {self.room_id}")

    @database_sync_to_async
    def remove_user_from_room_db(self):
        """
        Oda listesinin güncel kalması için ManyToMany alanından kullanıcıyı siler.
        """
        from games.models import Room # Model yolunun 'games.models' olduğundan emin ol
        try:
            room_obj = Room.objects.get(id=self.room_id)
            room_obj.users.remove(self.user)
            # Eğer odada kimse kalmadıysa bekleme durumuna al
            if room_obj.users.count() == 0:
                room_obj.status = 'waiting'
            room_obj.save()
        except Exception as e:
            print(f"Veritabanından kullanıcı çıkarma hatası: {e}")