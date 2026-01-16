from app.core.config import settings
from app.socket import socket_app
from app.api import app

# Combine Socket.IO + FastAPI
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
settings.THUMB_DIR.mkdir(parents=True, exist_ok=True)

application = socket_app
application.other_asgi_app = app
