import json

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer

from .models import Message


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope["user"]
        if not user.is_authenticated:
            await self.close()
            return

        self.room_name = self.scope["url_route"]["kwargs"]["room_name"]
        try:
            id_a, id_b = (int(part) for part in self.room_name.split("-"))
        except ValueError:
            await self.close()
            return

        if user.id not in (id_a, id_b):
            # Not a participant in this conversation — refuse the connection
            # rather than trusting the client-supplied room name.
            await self.close()
            return

        self.other_user_id = id_b if user.id == id_a else id_a
        self.group_name = f"chat_{self.room_name}"

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        content = (data.get("message") or "").strip()
        if not content:
            return

        message = await self._save_message(content)

        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "chat.message",
                "message": message.content,
                "sender_id": message.sender_id,
                "sender_name": self.scope["user"].name,
                "created_at": message.created_at.strftime("%H:%M"),
            },
        )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps(event))

    @database_sync_to_async
    def _save_message(self, content):
        return Message.objects.create(
            sender_id=self.scope["user"].id,
            receiver_id=self.other_user_id,
            content=content,
        )
