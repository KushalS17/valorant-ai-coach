"""
capture_client.py
OBS (obsws-python 1.7.2) + MSS capture client.
Provides: async get_frame(prefer_obs=True, source_name='Game Capture')
"""

import os
import base64
from typing import Any, Optional
import numpy as np
import cv2
from dotenv import load_dotenv

load_dotenv()

# --------------------------
# Safe imports
# --------------------------
try:
    import obsws_python as obs  # type: ignore
    # don't attempt to use ReqClient as a static type — Pylance gets confused
    HAS_OBS = True
    print("[capture_client] ✅ obsws-python available. OBS capture enabled.")
except Exception:
    obs = None
    HAS_OBS = False
    print("[capture_client] ⚠️ obsws-python not installed. OBS capture disabled.")

try:
    import mss  # type: ignore
    HAS_MSS = True
    print("[capture_client] ✅ mss available. Screen capture enabled.")
except Exception:
    mss = None
    HAS_MSS = False
    print("[capture_client] ⚠️ mss not installed. Screen capture disabled.")

# --------------------------
# Config (env)
# --------------------------
OBS_HOST = os.getenv("OBS_WS_URL", "localhost")
OBS_PORT = int(os.getenv("OBS_WS_PORT", "4455"))
OBS_PASSWORD = os.getenv("OBS_WS_PASSWORD", "")
OBS_SOURCE_NAME = os.getenv("OBS_SOURCE_NAME", "Game Capture")

FRAME_W = int(os.getenv("FRAME_RESIZE_WIDTH", "1280"))
FRAME_H = int(os.getenv("FRAME_RESIZE_HEIGHT", "720"))
SCREEN_INDEX = int(os.getenv("SCREEN_CAPTURE_INDEX", "0"))


# --------------------------
# Runtime client (Any to avoid Pylance typing issues)
# --------------------------
obs_client: Any = None


# --------------------------
# OBS helpers
# --------------------------
def init_obs() -> bool:
    """Initialize OBS ReqClient. Returns True on success."""
    global obs_client
    if not HAS_OBS or obs is None:
        return False
    try:
        # create a client instance using the library's ReqClient constructor
        obs_client = obs.ReqClient(host=OBS_HOST, port=OBS_PORT, password=OBS_PASSWORD)
        print(f"[capture_client] ✅ Connected to OBS at {OBS_HOST}:{OBS_PORT}")
        return True
    except Exception as e:
        print(f"[capture_client] ⚠️ Failed to connect to OBS: {e}")
        obs_client = None
        return False


def reconnect_obs() -> bool:
    """Reset and try to re-init OBS client."""
    global obs_client
    obs_client = None
    print("[capture_client] 🔄 Attempting to reconnect to OBS...")
    return init_obs()


def get_frame_from_obs(source_name: str = OBS_SOURCE_NAME):
    """Synchronous capture from OBS source (returns BGR ndarray or None)."""
    global obs_client
    if obs_client is None and not init_obs():
        print("[capture_client] OBS client not initialized")
        return None

    try:
        client = obs_client
        if client is None:
            print("[capture_client] OBS client is None")
            return None

        # obsws-python v1.7.2 request signature:
        # name, img_format, width, height, quality
        response = client.get_source_screenshot(
            name=source_name,
            img_format="png",
            width=1920,
            height=1080,
            quality=-1
        )

        image_data = getattr(response, "image_data", None)
        if not image_data:
            print(f"[capture_client] No image data from OBS source '{source_name}'")
            return None

        # decode base64 to bytes -> numpy -> opencv
        img_bytes = base64.b64decode(image_data.split(",")[-1])
        arr = np.frombuffer(img_bytes, np.uint8)
        frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        if frame is None:
            print("[capture_client] Failed to decode OBS frame")
            return None

        # resize to configured resolution
        if FRAME_W > 0 and FRAME_H > 0:
            frame = cv2.resize(frame, (FRAME_W, FRAME_H), interpolation=cv2.INTER_LINEAR)
        
        print(f"[capture_client] ✅ OBS frame captured: {frame.shape}")
        return frame

    except Exception as e:
        print(f"[capture_client] ⚠️ OBS capture error: {e}")
        # try reconnecting once
        reconnect_obs()
        return None


# --------------------------
# MSS screen fallback
# --------------------------
def get_frame_from_screen():
    """Synchronous screen capture fallback using MSS."""
    if not HAS_MSS or mss is None:
        return None
    try:
        with mss.mss() as sct:
            monitors = sct.monitors
            idx = min(SCREEN_INDEX + 1, len(monitors) - 1)
            monitor = monitors[idx]
            shot = sct.grab(monitor)
            frame = np.array(shot)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
            if FRAME_W > 0 and FRAME_H > 0:
                frame = cv2.resize(frame, (FRAME_W, FRAME_H), interpolation=cv2.INTER_LINEAR)
            return frame
    except Exception as e:
        print(f"[capture_client] ⚠️ Screen capture error: {e}")
        return None


# --------------------------
# Async wrapper used by recorder
# --------------------------
async def get_frame(prefer_obs: bool = True, source_name: str = OBS_SOURCE_NAME):
    """Async wrapper that returns a frame (BGR ndarray) or None.
    
    Args:
        prefer_obs: Whether to prefer OBS capture over other methods
        source_name: OBS source name for capture
    """
    # Original logic: OBS vs screen capture
    frame = get_frame_from_obs(source_name) if prefer_obs else get_frame_from_screen()
    if frame is None:
        frame = get_frame_from_screen() if prefer_obs else get_frame_from_obs(source_name)
    return frame


# --------------------------
# Cleanup
# --------------------------
def cleanup():
    global obs_client
    if obs_client is not None:
        try:
            obs_client.disconnect()
            print("[capture_client] 🔌 Disconnected from OBS.")
        except Exception:
            pass
        obs_client = None
