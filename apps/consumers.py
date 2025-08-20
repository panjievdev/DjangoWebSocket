import json
from channels.generic.websocket import AsyncWebsocketConsumer


class MatchesLiveConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = "matches_live"
        self.room_group_name = f"board_{self.room_name}"

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def send_matches(self, event):
        matches = event['matches']
        await self.send(text_data=json.dumps({
            'matches': matches
        }))
