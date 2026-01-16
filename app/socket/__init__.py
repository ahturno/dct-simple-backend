import socketio
from app.core.config import settings
from .events import register_events

# Create the Socket.IO async server
sio = socketio.AsyncServer(
    async_mode="asgi",
    cors_allowed_origins=["*"]
)

# Register modular events
register_events(sio)

# Export ASGI app
socket_app = socketio.ASGIApp(sio, socketio_path="socket.io")

