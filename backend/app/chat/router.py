import json
from collections import defaultdict

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter()


class ChatRoom:
    def __init__(self) -> None:
        # ws -> {"nickname": str, "role": str, "table": int|None}
        self.connections: dict[WebSocket, dict] = {}

    @property
    def online_count(self) -> int:
        return len(self.connections)

    async def join(self, ws: WebSocket, nickname: str, role: str, table: int | None) -> None:
        self.connections[ws] = {"nickname": nickname, "role": role, "table": table}
        label = f"{nickname} (Table {table})" if table else f"{nickname} (Staff)"
        await self.broadcast(
            {"type": "join", "nickname": label, "online": self.online_count},
            exclude=ws,
        )

    async def leave(self, ws: WebSocket) -> None:
        info = self.connections.pop(ws, {"nickname": "Unknown", "role": "guest", "table": None})
        label = f"{info['nickname']} (Table {info['table']})" if info["table"] else f"{info['nickname']} (Staff)"
        await self.broadcast(
            {"type": "leave", "nickname": label, "online": self.online_count}
        )

    async def send_message(self, ws: WebSocket, text: str) -> None:
        info = self.connections.get(ws, {"nickname": "Unknown", "role": "guest", "table": None})
        label = f"{info['nickname']} (Table {info['table']})" if info["table"] else f"{info['nickname']} (Staff)"
        await self.broadcast(
            {
                "type": "message",
                "nickname": label,
                "text": text,
                "role": info["role"],
                "table": info["table"],
            },
            exclude=ws,
        )

    async def broadcast(self, data: dict, exclude: WebSocket | None = None) -> None:
        msg = json.dumps(data)
        dead: list[WebSocket] = []
        for conn in self.connections:
            if conn is exclude:
                continue
            try:
                await conn.send_text(msg)
            except Exception:
                dead.append(conn)
        for conn in dead:
            self.connections.pop(conn, None)


_table_rooms: dict[str, ChatRoom] = defaultdict(ChatRoom)
_store_rooms: dict[str, ChatRoom] = defaultdict(ChatRoom)


@router.websocket("/ws/chat/{store_id}/{table_number}")
async def table_chat_websocket(websocket: WebSocket, store_id: int, table_number: int):
    """Chat room scoped to a specific table (customers at same table)."""
    await websocket.accept()
    room_key = f"{store_id}:{table_number}"
    room = _table_rooms[room_key]
    nickname = "Guest"

    try:
        while True:
            raw = await websocket.receive_text()
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                continue

            msg_type = data.get("type")

            if msg_type == "join":
                nickname = data.get("nickname", "Guest")[:20]
                await room.join(websocket, nickname, "customer", table_number)
                await websocket.send_text(
                    json.dumps({"type": "online", "count": room.online_count})
                )
            elif msg_type == "message":
                text = data.get("text", "")[:500]
                if text:
                    await room.send_message(websocket, text)

    except WebSocketDisconnect:
        await room.leave(websocket)
    except Exception:
        await room.leave(websocket)


@router.websocket("/ws/chat/{store_id}")
async def store_chat_websocket(websocket: WebSocket, store_id: int):
    """Store-wide chat room (customers + admin/staff). For customer-to-restaurant communication."""
    await websocket.accept()
    room_key = f"store:{store_id}"
    room = _store_rooms[room_key]
    nickname = "Guest"
    role = "customer"
    table = None

    try:
        while True:
            raw = await websocket.receive_text()
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                continue

            msg_type = data.get("type")

            if msg_type == "join":
                nickname = data.get("nickname", "Guest")[:20]
                role = data.get("role", "customer")
                table = data.get("table")
                await room.join(websocket, nickname, role, table)
                await websocket.send_text(
                    json.dumps({"type": "online", "count": room.online_count})
                )
            elif msg_type == "message":
                text = data.get("text", "")[:500]
                if text:
                    await room.send_message(websocket, text)

    except WebSocketDisconnect:
        await room.leave(websocket)
    except Exception:
        await room.leave(websocket)
