"""Conduit Chat bridge: WebSocket listener, call Cassie chat, post replies."""

import asyncio
import json
import logging
from urllib.parse import urlparse

import httpx
import websockets

logger = logging.getLogger(__name__)


def _ws_url(base_url: str) -> str:
    """Convert http(s) base URL to ws(s) for Conduit WebSocket (/ws)."""
    parsed = urlparse(base_url)
    scheme = "wss" if parsed.scheme == "https" else "ws"
    netloc = parsed.netloc or parsed.path.split("/")[0]
    return f"{scheme}://{netloc}/ws"


async def _call_cassie(cassie_base: str, user_id: str, message: str) -> str:
    """POST to Cassie chat API, return response text."""
    url = f"{cassie_base.rstrip('/')}/users/{user_id}/chat"
    async with httpx.AsyncClient(timeout=60.0) as client:
        r = await client.post(
            url,
            json={"message": message, "channel": "text"},
        )
        r.raise_for_status()
        data = r.json()
        return data.get("response", "").strip()


async def _send_conduit_message(
    conduit_base: str,
    token: str,
    conversation_type: str,
    conversation_id: int,
    content: str,
) -> None:
    """POST a message to a Conduit DM or room."""
    if conversation_type == "dm":
        path = f"/api/dms/{conversation_id}/messages"
    elif conversation_type == "room":
        path = f"/api/rooms/{conversation_id}/messages"
    else:
        logger.warning("[conduit] Unknown conversation_type %r", conversation_type)
        return
    url = f"{conduit_base.rstrip('/')}{path}"
    async with httpx.AsyncClient(timeout=10.0) as client:
        r = await client.post(
            url,
            headers={"Authorization": f"Bearer {token}"},
            json={"content": content},
        )
        r.raise_for_status()


async def _bridge_loop(
    ws_url: str,
    token: str,
    bot_username: str,
    cassie_base: str,
    conduit_base: str,
    stop: asyncio.Event,
) -> None:
    """Connect to Conduit WebSocket and process messages until stop is set."""
    bot_username_lower = bot_username.strip().lower()
    while not stop.is_set():
        try:
            uri = f"{ws_url}?token={token}"
            async with websockets.connect(uri, close_timeout=2) as ws:
                logger.info("[conduit] WebSocket connected")
                while not stop.is_set():
                    msg = await asyncio.wait_for(ws.recv(), timeout=30.0)
                    data = json.loads(msg)
                    if data.get("type") != "message":
                        continue
                    conv_type = data.get("conversation_type", "")
                    conv_id = data.get("conversation_id")
                    message = data.get("message") or {}
                    sender = (message.get("sender_username") or "").strip().lower()
                    content = (message.get("content") or "").strip()
                    if not content or sender == bot_username_lower:
                        continue
                    if conv_id is None:
                        continue
                    try:
                        response = await _call_cassie(cassie_base, sender, content)
                        if response:
                            await _send_conduit_message(
                                conduit_base, token, conv_type, conv_id, response
                            )
                    except Exception as e:
                        logger.exception("[conduit] Handle message failed: %s", e)
                        try:
                            await _send_conduit_message(
                                conduit_base,
                                token,
                                conv_type,
                                conv_id,
                                "Sorry, I had a hiccup. Try again?",
                            )
                        except Exception:
                            pass
        except asyncio.CancelledError:
            break
        except Exception as e:
            if stop.is_set():
                break
            logger.warning("[conduit] WebSocket error, reconnecting in 10s: %s", e)
            await asyncio.sleep(10)
    logger.info("[conduit] Bridge loop stopped")


def start_conduit_bridge(
    conduit_base_url: str,
    conduit_api_token: str,
    conduit_bot_username: str,
    conduit_cassie_base_url: str,
    stop: asyncio.Event,
) -> asyncio.Task | None:
    """Start the Conduit bridge in the background. Caller must set stop and await the task on shutdown."""
    if not conduit_api_token or not conduit_api_token.strip():
        logger.warning("[conduit] No API token configured, bridge not started")
        return None
    ws_url = _ws_url(conduit_base_url)
    task = asyncio.create_task(
        _bridge_loop(
            ws_url,
            conduit_api_token.strip(),
            conduit_bot_username,
            conduit_cassie_base_url,
            conduit_base_url,
            stop,
        ),
        name="conduit_bridge",
    )
    return task
