import os
import django  # Django'yu içe aktardığınızdan emin olun
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from dotenv import load_dotenv

# Ortam değişkenlerini yükle
load_dotenv()

# Django ayarlarını yükle
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()  # Django'yu başlatın (çok önemli)

# Kalan diğer importlar django.setup()'tan sonra olmalı
from channels.auth import AuthMiddlewareStack
from apps.chat.routing import websocket_urlpatterns as chat_websocket_urlpatterns
from apps.notifications.routing import websocket_urlpatterns as notification_websocket_urlpatterns
from utils.middlewares.jwt_auth import JWTAuthMiddleware  # Orta katmanınızı buraya dahil edin

# Combine websocket patterns from different apps
all_websocket_urlpatterns = chat_websocket_urlpatterns + notification_websocket_urlpatterns

# ASGI uygulaması
application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": JWTAuthMiddleware(
        URLRouter(all_websocket_urlpatterns)
    ),
})
