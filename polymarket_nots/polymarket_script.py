
import asyncio
import json
import requests
import websockets

BASE_URL = "https://gamma-api.polymarket.com/events"

def get_crypto_token_ids():
    token_ids = []

    r = requests.get(BASE_URL, params={"closed": "false"})
    events = r.json()

    for event in events:
        tags = [t["slug"].lower() for t in event.get("tags", [])]

        if "crypto" in tags:
            for market in event.get("markets", []):
                if "clobTokenIds" in market:
                    ids = market["clobTokenIds"]

                    if isinstance(ids, str):
                        ids = json.loads(ids)

                    token_ids.extend(ids)

    return token_ids


async def listen():
    token_ids = get_crypto_token_ids()

    uri = "wss://ws-subscriptions-clob.polymarket.com/ws/market"

    async with websockets.connect(uri) as websocket:

        subscribe_msg = {
            "type": "subscribe",
            "channel": "market",
            "market": token_ids
        }

        await websocket.send(json.dumps(subscribe_msg))

        print("Subscribed")

        while True:
            message = await websocket.recv()
            data = json.loads(message)

            print(data)


await listen()