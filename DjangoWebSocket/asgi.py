#
#
# import os
#
# from django.core.asgi import get_asgi_application
# from channels.routing import ProtocolTypeRouter, URLRouter
# from channels.auth import AuthMiddlewareStack
# import chat.routing
#
# os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'DjangoWebSocket.settings')
#
#
#
# application = ProtocolTypeRouter({
#     "http": get_asgi_application(),
#     "websocket": AuthMiddlewareStack(
#         URLRouter(
#             chat.routing.websocket_urlpatterns
#         )
#     ),
# })



import os
import django
from channels.auth import AuthMiddlewareStack
from channels.routing import ProtocolTypeRouter, URLRouter
from django.core.asgi import get_asgi_application

# ✅ BIRINCHI QADAM: DJANGO_SETTINGS_MODULE ni belgilang
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'DjangoWebSocket.settings')

# ✅ IKKINCHI QADAM: django.setup() ni chaqiring
django.setup()

# ✅ ENDIGINA boshqa routing va app modullarini import qiling
import apps.routing
import chat.routing

# Routing birlashtirish
routing = chat.routing.websocket_urlpatterns + apps.routing.websocket_urlpatterns

# ASGI application
application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": AuthMiddlewareStack(
        URLRouter(routing)
    ),
})

