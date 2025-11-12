import os
import asyncio
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from temporal.model import TemporalLSTM
from auto_recorder import AutoRecorder
import torch

load_dotenv()

app = FastAPI(title="Valorant AI Coach Backend")

# Enable CORS for frontend (React)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Load temporal model
TEMP_MODEL = os.getenv("TEMP_MODEL_PATH", "temporal_lstm.pt")
if os.path.exists(TEMP_MODEL):
    model = TemporalLSTM(emb_dim=512)
    model.load_state_dict(torch.load(TEMP_MODEL, map_location="cpu"))
    model.eval()
    temporal_model = model
    print("[Main] ✅ Temporal model loaded.")
else:
    temporal_model = None
    print("[Main] ⚠️ Temporal model not found; running without ML analysis.")

# Configurations
FRAME_RATE = int(os.getenv("FRAME_RATE", "4"))
VAL_API = os.getenv("VALORANT_API_URL", None)

# Shared queue for broadcasting WebSocket messages
broadcast_queue = asyncio.Queue()

# Initialize AutoRecorder
recorder = AutoRecorder(
    broadcast_queue,
    temporal_model=temporal_model,
    frame_rate=FRAME_RATE,
    valorant_api=VAL_API
)

@app.on_event("startup")
async def startup():
    print("[Main] 🚀 Starting AutoRecorder background task...")
    asyncio.create_task(recorder.run_loop())

@app.websocket("/ws/live")
async def ws_live(ws: WebSocket):
    await ws.accept()
    print("[Main] ✅ WebSocket client connected")
    try:
        while True:
            msg = await broadcast_queue.get()
            await ws.send_json(msg)
    except Exception as e:
        print("WebSocket closed:", e)
        await ws.close()

@app.get("/")
async def root():
    return {"message": "✅ Valorant AI Coach backend is running!"}

@app.get("/health")
async def health():
    return {"status": "ok"}
