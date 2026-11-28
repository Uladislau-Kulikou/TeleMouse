import asyncio
import websockets
import globals
from TeleMouse import TeleMouse

tmouse: TeleMouse | None = None

def set_mouse_sens(x=None, y=None):
    if x:
        globals.sensitivity[0] = x
    if y:
        globals.sensitivity[1] = y


def set_scroll_sens(x=None, y=None):
    if x:
        globals.scroll_sensitivity[0] = x
    if y:
        globals.scroll_sensitivity[1] = y


def set_mouse_threshold(x):
    globals.move_threshold = x


commands = {
    "mouse-vertical": lambda value: set_mouse_sens(y=value),
    "mouse-horizontal": lambda value: set_mouse_sens(x=value),
    "scroll-vertical": lambda x: set_scroll_sens(x, None),
    "scroll-horizontal": lambda x: set_scroll_sens(None, x),
    "mouse-threshold": lambda x: set_mouse_threshold(x),
    "video-quality": lambda x: tmouse.set_camera(x / 100),
    "camera-switch": lambda x: tmouse.set_camera_state(bool(x))
}

def processing_state_message():
    return "PROCESSING_ENABLED" if tmouse.react_to_gestures else "PROCESSING_PAUSED"


async def handler(websocket, on_processing_toggled):
    global tmouse
    await websocket.send("READY")
    async for message in websocket:
        print(f"Received: {message}")
        command, value = message.split(' ')
        value = float(value)

        if command == 'init':
            print("Initializing TeleMouse")
            if tmouse is None:
                tmouse = TeleMouse(cam_scaling=value / 100 if 0 < value <= 100 else 0.8,
                                   on_processing_toggled=on_processing_toggled)
            await websocket.send("INITIALIZED")
            await websocket.send(processing_state_message())

        if command == 'launch':
            print("Launching...")
            tmouse.launch()
            print("Launched")
            continue

        elif command == 'stop':
            exit()

        elif command in commands:
            commands[command](value)

        await websocket.send("OK")

async def main():
    print("Server is running")
    loop = asyncio.get_running_loop()

    def broadcast_toggle():
        websockets.broadcast(server.connections, processing_state_message())

    def on_processing_toggled():
        loop.call_soon_threadsafe(broadcast_toggle)

    async def handle_client(websocket):
        await handler(websocket, on_processing_toggled)

    async with websockets.serve(handle_client, "127.0.0.1", 37893, reuse_address=True) as server:
        await asyncio.Future()  # keep alive


if __name__ == "__main__":
    asyncio.run(main())
