import json
from datetime import datetime
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from apps.models import Match




class MatchConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()
        await self.send(text_data=json.dumps({
            'type': 'initial_data',
            'matches': []
        }))
        print("WebSocket Ulandi")

    async def disconnect(self, close_code):
        print("WebSocket Uzildi")

    async def receive(self, text_data):
        print("Frontend yubordi:", text_data)


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # URL'dan room_name ni olish
        self.room_name = self.scope['url_route']['kwargs']['room_name']

        # Group nomini Channels talabiga moslashtirish
        self.room_group_name = f"chat_{self.sanitize_group_name(self.room_name)}"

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

    async def receive(self, text_data):
        data = json.loads(text_data)
        message = data['message']

        # Send message to room group
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message
            }
        )

    async def chat_message(self, event):
        message = event['message']

        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'message': message
        }))

    def sanitize_group_name(self, name):
        """
        Group nomidan Channels uchun ruxsat berilmagan belgilarni olib tashlash.
        Faqat ASCII alfanumerik, -, _, . belgilar qolsin.
        """
        return ''.join(
            c if c.isalnum() or c in ['-', '_', '.'] else '_' for c in name
        )


class PrivateChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # URL'dan receiver va sender ni olish
        receiver = self.scope['url_route']['kwargs']['receiver']
        sender = self.scope['url_route']['kwargs']['sender']

        # Har ikkisini birlashtirib room nomini yaratish
        raw_room_name = "_".join(sorted([receiver, sender]))

        # Group nomini Channels talabiga moslashtirish
        self.room_group_name = f"chat_{self.sanitize_group_name(raw_room_name)}"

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

    async def receive(self, text_data):
        data = json.loads(text_data)
        message = data['message']

        # Send message to room group
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message
            }
        )

    async def chat_message(self, event):
        message = event['message']

        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'message': message
        }))

    def sanitize_group_name(self, name):
        """
        Group nomidan Channels uchun ruxsat berilmagan belgilarni olib tashlash.
        """
        return ''.join(
            c if c.isalnum() or c in ['-', '_', '.'] else '_' for c in name
        )


class SelfChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user_id = self.scope['url_route']['kwargs']['user_id']
        self.room_group_name = f'self_chat_{self.user_id}'

        # Faqat o'zi bilan chat qilish uchun ruxsat berish
        if not self.validate_user():
            await self.close()
            return

        # Guruhga qo'shilish
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()
        await self.send(text_data=json.dumps({
            'type': 'system',
            'message': f'Xush kelibsiz! Siz o\'zingiz bilan chat qilish rejimidasiz.'
        }))

    async def disconnect(self, close_code):
        # Guruhdan chiqish
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
            message = data['message']

            # Xabarni qayta ishlash
            processed_message = f"{self.user_id}: {message}"

            # Xabarni guruhga yuborish
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_message',
                    'message': processed_message,
                    'sender': self.user_id,
                    'timestamp': datetime.now().isoformat()
                }
            )

            # Xabarni saqlash (ixtiyoriy)
            await self.save_message(message)

        except Exception as e:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': f'Xatolik: {str(e)}'
            }))

    async def chat_message(self, event):
        # Xabarni WebSocket orqali yuborish
        await self.send(text_data=json.dumps({
            'type': 'chat',
            'message': event['message'],
            'sender': event['sender'],
            'timestamp': event['timestamp']
        }))

    def validate_user(self):
        """Foydalanuvchini tekshirish"""
        # Bu yerda haqiqiy tekshiruv logikasi bo'lishi kerak
        return True

    @database_sync_to_async
    def save_message(self, message):
        """Xabarni ma'lumotlar bazasiga saqlash"""
        # Agar model mavjud bo'lsa, saqlash logikasi
        pass





class MatchConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # Guruhga qo'shilish
        await self.channel_layer.group_add(
            'matches_updates',
            self.channel_name
        )
        await self.accept()

        # Ulanishda mavjud ma'lumotlarni yuborish
        matches = await self.get_all_matches()
        await self.send(text_data=json.dumps({
            'type': 'initial_data',
            'matches': matches
        }))

    async def disconnect(self, close_code):
        # Guruhdan chiqish
        await self.channel_layer.group_discard(
            'matches_updates',
            self.channel_name
        )

    async def receive(self, text_data):
        # Client dan kelgan xabarlarni qayta ishlash
        try:
            data = json.loads(text_data)
            if data.get('type') == 'get_matches':
                matches = await self.get_all_matches()
                await self.send(text_data=json.dumps({
                    'type': 'matches_data',
                    'matches': matches
                }))
        except json.JSONDecodeError:
            pass

    # Database signal dan kelgan xabarni qayta ishlash
    async def match_update(self, event):
        message = event['message']

        await self.send(text_data=json.dumps({
            'type': 'match_update',
            'data': message
        }))

    @database_sync_to_async
    def get_all_matches(self):
        matches = Match.objects.all().values(
            'id', 'home_team', 'away_team',
            'home_score', 'away_score', 'status'
        )
        return list(matches)