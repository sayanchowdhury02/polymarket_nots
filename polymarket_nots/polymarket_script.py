import asyncio
import json
import requests
import websockets

BASE_URL = "https://gamma-api.polymarket.com/events"
WS_URL = "wss://ws-subscriptions-clob.polymarket.com/ws/market"


def get_crypto_token_ids():
    token_ids = []

    try:
        r = requests.get(BASE_URL, params={"closed": "false"}, timeout=10)
        r.raise_for_status()
        events = r.json()
    except Exception as e:
        print("Error fetching events:", e)
        return token_ids

    for event in events:
        tags = [t.get("slug", "").lower() for t in event.get("tags", [])]

        if "crypto" in tags:
            for market in event.get("markets", []):

                ids = market.get("clobTokenIds")

                if ids:
                    if isinstance(ids, str):
                        try:
                            ids = json.loads(ids)
                        except:
                            continue

                    token_ids.extend(ids)

    return token_ids


async def listen():

    token_ids = get_crypto_token_ids()
    print("Token count:", len(token_ids))

    if not token_ids:
        print("No tokens found")
        return

    subscribe_msg = {
        "type": "market",
        "assets_ids": token_ids
    }

    while True:
        try:
            async with websockets.connect(WS_URL) as websocket:

                await websocket.send(json.dumps(subscribe_msg))
                print("Subscribed to websocket")

                while True:
                    message = await websocket.recv()

                    try:
                        data = json.loads(message)
                        print(data)
                    except json.JSONDecodeError:
                        print("Non-JSON message:", message)

        except Exception as e:
            print("WebSocket error:", e)
            print("Reconnecting in 5 seconds...")
            await asyncio.sleep(5)


def main():
    asyncio.run(listen())


if __name__ == "__main__":
    main()