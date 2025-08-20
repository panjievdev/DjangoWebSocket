
# chat/routing.py
from django.urls import re_path

import DjangoWebSocket.asgi
from apps import consumers
from .consumers import ChatConsumer, PrivateChatConsumer

websocket_urlpatterns = [
    # re_path(r'ws/chat/(?P<room_name>\w+)/$', consumers.ChatConsumer.as_asgi()),
    # re_path(r'ws/private-chat/(?P<receiver>\w+)/(?P<sender>\w+)/$', consumers.PrivateChatConsumer.as_asgi()),
    # re_path(r'ws/self_chat/(?P<user_id>\w+)/$', consumers.SelfChatConsumer.as_asgi()),
    # re_path(r'ws/matches/$', consumers.MatchConsumer.as_asgi()),
]

# makefile
# socker:
#     daphne -b 0.0.0.0 -p 8080 DjangoWebSocket.asgi.application