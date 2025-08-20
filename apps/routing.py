
from django.urls import re_path

from apps.consumers import MatchesLiveConsumer

websocket_urlpatterns = [
    re_path(r'ws/matches-live/$', MatchesLiveConsumer.as_asgi()),
]

# makefile
# socker:
#     daphne -b 0.0.0.0 -p 8080 DjangoWebSocket.asgi.application