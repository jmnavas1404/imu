"""Local BLE bridge for browsers without Web Bluetooth.

Run this on the computer that has the Bluetooth adapter and sensor. It serves
the dashboard from localhost and uses the native Capture2Go Python SDK for BLE.
"""

import asyncio
import json
import math
from pathlib import Path

import capture2go as c2g
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
import uvicorn


ROOT = Path(__file__).resolve().parent
DASHBOARD = ROOT / "content" / "imu_dashboard.html"
app = FastAPI(title="Capture2Go local BLE bridge")

events: asyncio.Queue = asyncio.Queue()
stop_requested: asyncio.Event | None = None
stream_task: asyncio.Task | None = None
sensor = None


class ConnectRequest(BaseModel):
    device_name: str


def normalize_device_name(raw: str) -> str:
    name = raw.strip().replace(" ", "")
    low = name.lower()
    if low.startswith("imu_"):
        return "IMU_" + low[4:]
    if low.startswith("imu"):
        return "IMU_" + low[3:]
    if 3 <= len(low) <= 8 and all(c in "0123456789abcdef" for c in low):
        return "IMU_" + low
    return name


async def emit(kind: str, **payload) -> None:
    await events.put({"type": kind, **payload})


async def stream_sensor(device_name: str, stop_event: asyncio.Event) -> None:
    global sensor
    pending = None
    try:
        await emit("status", message=f"Searching for {device_name}…")
        sensor, = await c2g.connect([device_name])
        await sensor.init(setTime=True, abortStreaming=True)
        await emit("status", message="Configuring the 200 Hz stream…")
        await sensor.send(c2g.pkg.CmdSetMeasurementMode(
            fullPackedMode=c2g.pkg.SamplingMode.MODE_200HZ,
            statusMode=1,
        ))
        await sensor.send(c2g.pkg.CmdStartStreaming())
        await emit("connected", message=f"Streaming from {device_name}.")

        aiter = sensor.__aiter__()
        while not stop_event.is_set():
            if pending is None:
                pending = asyncio.ensure_future(aiter.__anext__())
            done, _ = await asyncio.wait({pending}, timeout=0.4)
            if not done:
                continue
            packet, pending = pending.result(), None
            if isinstance(packet, c2g.pkg.DataFullPacked):
                data = packet.parse()
                gyr = [[math.degrees(float(v)) for v in row]
                       for row in data["gyr"]]
                acc = [[float(v) for v in row] for row in data["acc"]]
                mag = [[float(v) for v in row] for row in data["mag"]]
                await emit("samples", gyr=gyr, acc=acc, mag=mag)

    except StopAsyncIteration:
        pass
    except asyncio.CancelledError:
        raise
    except Exception as exc:
        await emit("error", message=f"{type(exc).__name__}: {exc}")
    finally:
        if pending is not None and not pending.done():
            pending.cancel()
        if sensor is not None:
            try:
                await sensor.send(c2g.pkg.CmdStopStreaming())
            except Exception:
                pass
            try:
                await sensor.disconnect()
            except Exception:
                pass
            sensor = None
        await emit("disconnected", message="Sensor disconnected.")


@app.get("/")
async def dashboard():
    return FileResponse(DASHBOARD, media_type="text/html")


@app.get("/api/health")
async def health():
    return {"ok": True, "backend": "capture2go-python"}


@app.post("/api/connect")
async def connect(request: ConnectRequest):
    global stop_requested, stream_task
    if stream_task is not None and not stream_task.done():
        raise HTTPException(status_code=409, detail="A sensor session is already active")
    device_name = normalize_device_name(request.device_name)
    if not device_name:
        raise HTTPException(status_code=422, detail="Enter the sensor name, e.g. IMU_3dbe7")
    while not events.empty():
        events.get_nowait()
    stop_requested = asyncio.Event()
    stream_task = asyncio.create_task(stream_sensor(device_name, stop_requested))
    return {"ok": True}


@app.post("/api/disconnect")
async def disconnect():
    if stop_requested is not None:
        stop_requested.set()
    return {"ok": True}


@app.get("/api/events")
async def event_stream():
    async def generate():
        while True:
            try:
                item = await asyncio.wait_for(events.get(), timeout=15)
                yield f"data: {json.dumps(item, separators=(',', ':'))}\n\n"
                if item.get("type") == "disconnected":
                    return
            except asyncio.TimeoutError:
                yield ": keep-alive\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


if __name__ == "__main__":
    print("Open http://127.0.0.1:8765 in any browser on this computer.")
    uvicorn.run(app, host="127.0.0.1", port=8765, log_level="info")
