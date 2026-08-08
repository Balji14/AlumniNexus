from channels.testing import WebsocketCommunicator
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import User

from .consumers import ChatConsumer
from .models import Message, room_name_for

IN_MEMORY_LAYER = {"default": {"BACKEND": "channels.layers.InMemoryChannelLayer"}}


class ContactListTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(email="s@test.com", password="pw12345", name="S", role=User.Role.STUDENT)
        self.alumni = User.objects.create_user(email="a@test.com", password="pw12345", name="A", role=User.Role.ALUMNI)
        self.admin = User.objects.create_user(email="ad@test.com", password="pw12345", name="Ad", role=User.Role.ADMIN)

    def test_student_sees_only_alumni(self):
        self.client.force_login(self.student)
        response = self.client.get(reverse("chat:contacts"))
        contacts = list(response.context["contacts"])
        self.assertEqual(contacts, [self.alumni])

    def test_alumni_sees_only_students(self):
        self.client.force_login(self.alumni)
        response = self.client.get(reverse("chat:contacts"))
        contacts = list(response.context["contacts"])
        self.assertEqual(contacts, [self.student])

    def test_admin_cannot_reach_chat(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse("chat:contacts")).status_code, 403)

    def test_message_history_requires_login(self):
        response = self.client.get(reverse("chat:room", args=[self.alumni.pk]))
        self.assertEqual(response.status_code, 302)  # redirected to login

    def test_cannot_open_room_with_same_role_user(self):
        other_student = User.objects.create_user(email="s2@test.com", password="pw12345", name="S2", role=User.Role.STUDENT)
        self.client.force_login(self.student)
        response = self.client.get(reverse("chat:room", args=[other_student.pk]))
        self.assertEqual(response.status_code, 403)

    def test_room_only_shows_messages_between_the_two_parties(self):
        outsider = User.objects.create_user(email="out@test.com", password="pw12345", name="Out", role=User.Role.ALUMNI)
        Message.objects.create(sender=self.student, receiver=self.alumni, content="hi")
        Message.objects.create(sender=self.student, receiver=outsider, content="not yours")
        self.client.force_login(self.student)
        response = self.client.get(reverse("chat:room", args=[self.alumni.pk]))
        history = list(response.context["history"])
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0].content, "hi")


@override_settings(CHANNEL_LAYERS=IN_MEMORY_LAYER)
class ChatConsumerTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(email="s@test.com", password="pw12345", name="S", role=User.Role.STUDENT)
        self.alumni = User.objects.create_user(email="a@test.com", password="pw12345", name="A", role=User.Role.ALUMNI)

    async def _connected_communicator(self, user, other_id):
        room = room_name_for(user.id, other_id)
        communicator = WebsocketCommunicator(ChatConsumer.as_asgi(), f"/ws/chat/{room}/")
        communicator.scope["url_route"] = {"kwargs": {"room_name": room}}
        communicator.scope["user"] = user
        connected, _ = await communicator.connect()
        self.assertTrue(connected)
        return communicator

    async def test_message_round_trip_between_both_participants(self):
        student_ws = await self._connected_communicator(self.student, self.alumni.id)
        alumni_ws = await self._connected_communicator(self.alumni, self.student.id)

        await student_ws.send_json_to({"message": "Hello!"})

        received_by_alumni = await alumni_ws.receive_json_from()
        self.assertEqual(received_by_alumni["message"], "Hello!")
        self.assertEqual(received_by_alumni["sender_id"], self.student.id)

        received_by_student = await student_ws.receive_json_from()
        self.assertEqual(received_by_student["message"], "Hello!")

        await student_ws.disconnect()
        await alumni_ws.disconnect()

    async def test_unauthenticated_connection_is_rejected(self):
        from django.contrib.auth.models import AnonymousUser

        room = room_name_for(self.student.id, self.alumni.id)
        communicator = WebsocketCommunicator(ChatConsumer.as_asgi(), f"/ws/chat/{room}/")
        communicator.scope["url_route"] = {"kwargs": {"room_name": room}}
        communicator.scope["user"] = AnonymousUser()
        connected, _ = await communicator.connect()
        self.assertFalse(connected)

    async def test_third_party_cannot_join_someone_elses_room(self):
        outsider = await self._create_outsider()
        room = room_name_for(self.student.id, self.alumni.id)
        communicator = WebsocketCommunicator(ChatConsumer.as_asgi(), f"/ws/chat/{room}/")
        communicator.scope["url_route"] = {"kwargs": {"room_name": room}}
        communicator.scope["user"] = outsider
        connected, _ = await communicator.connect()
        self.assertFalse(connected)

    async def _create_outsider(self):
        from channels.db import database_sync_to_async

        return await database_sync_to_async(User.objects.create_user)(
            email="out@test.com", password="pw12345", name="Out", role=User.Role.ALUMNI,
        )

    async def test_saved_message_persists_to_database(self):
        from channels.db import database_sync_to_async

        student_ws = await self._connected_communicator(self.student, self.alumni.id)
        await student_ws.send_json_to({"message": "Persisted?"})
        await student_ws.receive_json_from()
        await student_ws.disconnect()

        exists = await database_sync_to_async(Message.objects.filter(content="Persisted?").exists)()
        self.assertTrue(exists)
