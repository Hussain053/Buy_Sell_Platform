import asyncio
import json
import logging

import websockets

from app.services.delta_rest import delta

log = logging.getLogger(__name__)
PUBLIC_WS = "wss://public-socket.india.delta.exchange"


class MarketStream:
    def __init__(self):
        self.clients: set[asyncio.Queue] = set()
        self.status = "disconnected"
        self.task: asyncio.Task | None = None

    async def start(self):
        if not self.task or self.task.done():
            self.task = asyncio.create_task(self._run())

    async def stop(self):
        if self.task:
            self.task.cancel()

    async def subscribe(self):
        queue: asyncio.Queue = asyncio.Queue(maxsize=100)
        self.clients.add(queue)
        return queue

    def unsubscribe(self, queue: asyncio.Queue):
        self.clients.discard(queue)

    async def publish(self, event: dict):
        for queue in list(self.clients):
            if queue.full():
                try:
                    queue.get_nowait()
                except asyncio.QueueEmpty:
                    pass
            queue.put_nowait(event)

    async def _run(self):
        delay = 1
        while True:
            try:
                async with websockets.connect(PUBLIC_WS, ping_interval=25, ping_timeout=10) as ws:
                    self.status = "connected"
                    delay = 1
                    await self.publish({"type": "connection", "status": self.status})
                    await ws.send(json.dumps({"type": "subscribe", "payload": {"channels": [
                        {"name": "ticker", "symbols": ["BTCUSD"]},
                        {"name": "spot_price", "symbols": [".DEXBTUSD"]},
                        {"name": "candlestick_1m", "symbols": ["BTCUSD"]},
                    ]}}))
                    async for raw in ws:
                        try:
                            await self.publish(json.loads(raw))
                        except json.JSONDecodeError:
                            continue
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                self.status = "disconnected"
                log.warning("Delta public WebSocket disconnected (%s)", exc.__class__.__name__)
                await self.publish({"type": "connection", "status": self.status})
                await asyncio.sleep(delay)
                delay = min(delay * 2, 30)


market_stream = MarketStream()
