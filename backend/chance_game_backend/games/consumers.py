import json
from channels.generic.websocket import AsyncWebsocketConsumer

ROOMS = {}

class GameConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_id = self.scope["url_route"]["kwargs"]["room_id"]
        self.room_group_name = f"game_{self.room_id}"

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

        if self.room_id not in ROOMS:
            ROOMS[self.room_id] = {
                "players": [],
                "turn": None,
                "started": False
            }

        room = ROOMS[self.room_id]

        if len(room["players"]) >= 2:
            await self.send(json.dumps({
                "type": "error",
                "message": "Room is full"
            }))
            await self.close()
            return

        room["players"].append(self.channel_name)

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "broadcast_message",
                "data": {
                    "type": "player_joined",
                    "count": len(room["players"])
                }
            }
        )

        if len(room["players"]) == 2:
            room["started"] = True
            room["turn"] = room["players"][0]

            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    "type": "broadcast_message",
                    "data": {
                        "type": "game_start",
                        "turn": room["turn"]
                    }
                }
            )

    async def receive(self, text_data):
        data = json.loads(text_data)
        room = ROOMS[self.room_id]

        if not room["started"]:
            return

        if self.channel_name != room["turn"]:
            await self.send(json.dumps({
                "type": "error",
                "message": "Not your turn"
            }))
            return

        players = room["players"]
        room["turn"] = players[1] if room["turn"] == players[0] else players[0]

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "broadcast_message",
                "data": {
                    "type": "move",
                    "payload": data,
                    "next_turn": room["turn"]
                }
            }
        )

    async def broadcast_message(self, event):
        await self.send(text_data=json.dumps(event["data"]))

    async def disconnect(self, close_code):
        room = ROOMS.get(self.room_id)

        if room and self.channel_name in room["players"]:
            room["players"].remove(self.channel_name)

            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    "type": "broadcast_message",
                    "data": {
                        "type": "game_over",
                        "reason": "player_disconnected"
                    }
                }
            )

            del ROOMS[self.room_id]

        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
