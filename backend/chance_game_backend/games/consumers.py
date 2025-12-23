from asgiref.sync import sync_to_async
import json
import jwt
import random
from channels.generic.websocket import AsyncWebsocketConsumer
from django.conf import settings
from urllib.parse import parse_qs

ROOMS = {}

class GameConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        # 1. Token Doğrulama (Aynı bıraktık)
        query_string = self.scope['query_string'].decode('utf-8')
        params = parse_qs(query_string)
        token = params.get('token', [None])[0]

        if not token:
            await self.close(code=4002)
            return

        try:
            decoded_data = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
            self.user = await self.get_user(decoded_data['user_id'])
            self.scope['user'] = self.user
        except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
            await self.close(code=4001)
            return

        self.room_id = str(self.scope["url_route"]["kwargs"]["room_id"])
        self.group_name = f"game_{self.room_id}"

        # 2. Oda Bilgilerini Veritabanından ve Modellerden Çek
        if self.room_id not in ROOMS:
            room_db = await self.get_room_from_db(self.room_id)
            if not room_db:
                await self.close(code=4004)
                return

            # BetLevel modelindeki ayarları alıyoruz
            settings_obj = room_db.bet_level 
            
            ROOMS[self.room_id] = {
                "players": {},
                "started": False,
                "turn": None,
                "entry_fee": settings_obj.required_balance, # Lobi giriş ücreti
                "min_val": settings_obj.min_bet,            # Lobi min sayı
                "max_val": settings_obj.max_bet,            # Lobi max sayı
                "secret": random.randint(settings_obj.min_bet, settings_obj.max_bet)
            }

        room = ROOMS[self.room_id]
        room["players"][self.user.id] = self.user.username

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

        # Herkese yeni oyuncu katıldığını bildir
        await self.channel_layer.group_send(self.group_name, {
            "type": "broadcast_message",
            "data": {
                "type": "player_joined",
                "username": self.user.username,
                "players": room["players"],
                "count": len(room["players"])
            }
        })

        # 3. Oyun Başlatma (Dinamik Ayarlarla)
        if len(room["players"]) == 2 and not room["started"]:
            room["started"] = True
            room["turn"] = random.choice(list(room["players"].keys()))
            
            # Gizli sayıyı lobi aralığına göre tekrar üret (Garanti olsun)
            room["secret"] = random.randint(room["min_val"], room["max_val"])

            await self.channel_layer.group_send(self.group_name, {
                "type": "broadcast_message",
                "data": {
                    "type": "game_start",
                    "turn": room["turn"],
                    "turn_username": room["players"][room["turn"]],
                    "min": room["min_val"],
                    "max": room["max_val"],
                    "entry_fee": room["entry_fee"]
                }
            })

    async def receive(self, text_data):
        data = json.loads(text_data)
        room = ROOMS.get(self.room_id)

        if not room or not room["started"] or room["turn"] != self.user.id:
            return

        try:
            guess_number = int(data.get("guess"))
        except (ValueError, TypeError):
            return

        correct = guess_number == room["secret"]
        
        if correct:
            await self.finish_game(room, self.user.id)
        else:
            hint = "higher" if guess_number < room["secret"] else "lower"
            players = list(room["players"].keys())
            next_turn = players[1] if players[0] == self.user.id else players[0]
            room["turn"] = next_turn

            await self.channel_layer.group_send(self.group_name, {
                "type": "broadcast_message",
                "data": {
                    "type": "guess_result",
                    "username": self.user.username,
                    "guess": guess_number,
                    "correct": False,
                    "hint": hint,
                    "next_turn": next_turn,
                    "next_turn_username": room["players"][next_turn]
                }
            })

    async def finish_game(self, room, winner_id):
        players = list(room["players"].keys())
        loser_id = [pid for pid in players if pid != winner_id][0]
        
        # Dinamik ücreti kullanıyoruz
        bet = room["entry_fee"]

        # Bakiyeleri veritabanında güncelle
        await self.update_balance(winner_id, loser_id, bet)

        await self.channel_layer.group_send(self.group_name, {
            "type": "broadcast_message",
            "data": {
                "type": "game_over",
                "winner_id": winner_id,
                "winner_username": room["players"][winner_id],
                "secret": room["secret"],
                "prize": bet # Kazanan rakibinden bu kadar coin alır
            }
        })

        ROOMS.pop(self.room_id, None)
        await self.clear_room_in_db()

    # --- VERİTABANI İŞLEMLERİ (Sadece gerekli olanlar) ---

    @sync_to_async
    def get_room_from_db(self, room_id):
        from games.models import Room
        return Room.objects.select_related('bet_level').filter(id=room_id).first()

    @sync_to_async
    def get_user(self, user_id):
        from django.contrib.auth import get_user_model
        return get_user_model().objects.get(id=user_id)

    @sync_to_async
    def update_balance(self, winner_id, loser_id, bet):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        try:
            winner = User.objects.get(id=winner_id)
            loser = User.objects.get(id=loser_id)

            loser.coin = (loser.coin or 0) - bet
            winner.coin = (winner.coin or 0) + bet

            loser.save()
            winner.save()
        except:
            pass

    @sync_to_async
    def clear_room_in_db(self):
        from games.models import Room
        Room.objects.filter(id=self.room_id).delete()

    async def broadcast_message(self, event):
        await self.send(json.dumps(event["data"]))

    async def disconnect(self, close_code):
        room = ROOMS.get(self.room_id)
        if room and self.user.id in room["players"]:
            del room["players"][self.user.id]
        await self.channel_layer.group_discard(self.group_name, self.channel_name)