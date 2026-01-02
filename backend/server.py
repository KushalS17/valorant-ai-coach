import os
import asyncio
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from temporal.model import TemporalLSTM
from auto_recorder import AutoRecorder
import torch
from perception.hud_detector import detect_buy_phase


load_dotenv()

app = FastAPI(title="Valorant AI Coach Backend")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# ------------------------------------------------------------
#  AUTO–SEARCH TEMPORAL MODEL
# ------------------------------------------------------------
def find_model(filename="temporal_lstm.pt"):
    print("[Model] 🔍 Searching for model file...")
    for root, dirs, files in os.walk("."):
        if filename in files:
            full_path = os.path.join(root, filename)
            print(f"[Model] ✅ Found model at: {full_path}")
            return full_path
    print("[Model] ❌ Model not found in project directory.")
    return None


MODEL_PATH = find_model()

if MODEL_PATH:
    try:
        model = TemporalLSTM(emb_dim=512)
        model.load_state_dict(torch.load(MODEL_PATH, map_location="cpu"))
        model.eval()
        temporal_model = model
        print("[Model] 🎉 Model loaded successfully.")
    except Exception as e:
        print(f"[Model] ❌ Error loading model: {e}")
        temporal_model = None
else:
    temporal_model = None
    print("[Model] ⚠️ Running WITHOUT ML analysis.")


# ------------------------------------------------------------
#  CONFIG
# ------------------------------------------------------------
FRAME_RATE = int(os.getenv("FRAME_RATE", "4"))
VAL_API = os.getenv("VALORANT_API_URL", None)

broadcast_queue = asyncio.Queue()

recorder = AutoRecorder(
    broadcast_queue=broadcast_queue,
    temporal_model=temporal_model,
    frame_rate=FRAME_RATE,
    valorant_api=VAL_API
)




# ------------------------------------------------------------
#  STARTUP EVENT
# ------------------------------------------------------------
@app.on_event("startup")
async def startup():
    print("[Main] 🚀 Starting AutoRecorder background task...")
    asyncio.create_task(recorder.run_loop())


# ------------------------------------------------------------
#  WEBSOCKET FOR LIVE FEEDBACK
# ------------------------------------------------------------
@app.websocket("/ws/live")
async def ws_live(ws: WebSocket):
    await ws.accept()
    print("[Main] ✅ WebSocket client connected")
    try:
        while True:
            msg = await broadcast_queue.get()
            await ws.send_json(msg)
    except Exception as e:
        print("[WebSocket] ❌ Closed:", e)
        await ws.close()


# ------------------------------------------------------------
#  BASIC HEALTH ENDPOINTS
# ------------------------------------------------------------
@app.get("/")
async def root():
    return {"message": "✅ Valorant AI Coach backend is running!"}

@app.get("/health")
async def health():
    return {"status": "ok"}





