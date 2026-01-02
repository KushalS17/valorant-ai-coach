"""
genai_reasoner.py
Provides Gemini Vision reasoning for Valorant AI Coach.
Migrated from OpenAI GPT-5 Vision to Google Gemini Pro Vision.
"""

import os
import base64
import asyncio
import json
import requests
import cv2
from dotenv import load_dotenv
from typing import Any, List, Dict, Optional

# Load .env from backend directory
backend_dir = os.path.dirname(os.path.dirname(__file__))
env_path = os.path.join(backend_dir, '.env')
load_dotenv(env_path)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise EnvironmentError("⚠️ Missing GEMINI_API_KEY in .env file!")

# Import Gemini functions
try:
    from .gemini_reasoner import ask_gemini_vision, analyze_clip as gemini_analyze_clip
    HAS_GEMINI = True
    print("[reasoner] ✅ Gemini Vision available")
except ImportError:
    HAS_GEMINI = False
    print("[reasoner] ❌ Gemini Vision not available")

# Legacy OpenAI fallback (if needed)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
HAS_OPENAI = bool(OPENAI_API_KEY)


# =============================================================
# Helper: Convert frame → base64
# =============================================================
def encode_frame_to_base64(frame_bgr) -> str:
    if frame_bgr is None:
        raise ValueError("Empty frame passed to encoder.")
    _, buf = cv2.imencode(".jpg", frame_bgr, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
    b64 = base64.b64encode(buf.tobytes()).decode("utf-8")
    return f"data:image/jpeg;base64,{b64}"


# =============================================================
# Ask Gemini Vision (primary method)
# =============================================================
async def ask_gpt5_vision(prompt: str, keyframes_bgr: Optional[List[Any]] = None) -> str:
    """
    Async Gemini Vision query (replaces GPT-5 Vision).
    Used by AutoRecorder for quick analysis.
    """
    if HAS_GEMINI:
        return await ask_gemini_vision(prompt, keyframes_bgr)
    elif HAS_OPENAI:
        # Fallback to OpenAI if available
        return await ask_openai_vision_fallback(prompt, keyframes_bgr)
    else:
        return "❌ No AI service available. Please configure GEMINI_API_KEY or OPENAI_API_KEY"


async def ask_openai_vision_fallback(prompt: str, keyframes_bgr: Optional[List[Any]] = None) -> str:
    """Fallback to OpenAI if Gemini is not available."""
    try:
        url = "https://api.openai.com/v1/responses"
        headers = {
            "Authorization": f"Bearer {OPENAI_API_KEY}",
            "Content-Type": "application/json"
        }

        content = [{"type": "text", "text": prompt}]
        if keyframes_bgr:
            for f in keyframes_bgr:
                content.append({"type": "image_url", "image_url": encode_frame_to_base64(f)})

        payload = {
            "model": "gpt-4o-mini",
            "input": [{"role": "user", "content": content}],
        }

        response = await asyncio.to_thread(
            requests.post,
            url,
            headers=headers,
            json=payload,
            timeout=40,
        )
        response.raise_for_status()
        data = response.json()
        text = (
            data.get("output", [{}])[0]
            .get("content", [{}])[0]
            .get("text", "No response generated.")
        )
        return text
    except Exception as e:
        return f"[OpenAI fallback] ❌ {e}"


# =============================================================
# Analyze multi-frame clip
# =============================================================
async def analyze_clip(frames: List[Any], summary: Optional[str] = None) -> Dict[str, Any]:
    """
    Full-clip Gemini Vision analysis with structured JSON response.
    """
    if HAS_GEMINI:
        return await gemini_analyze_clip(frames, summary)
    elif HAS_OPENAI:
        return await analyze_clip_openai_fallback(frames, summary)
    else:
        return {"error": "No AI service available. Please configure GEMINI_API_KEY or OPENAI_API_KEY"}


async def analyze_clip_openai_fallback(frames: List[Any], summary: Optional[str] = None) -> Dict[str, Any]:
    """Fallback to OpenAI if Gemini is not available."""
    if not frames:
        return {"error": "No frames provided."}

    # Pick up to 3 keyframes
    keyframes = [frames[0]]
    if len(frames) > 2:
        keyframes.append(frames[len(frames)//2])
        keyframes.append(frames[-1])

    payload = {
        "model": "gpt-5-vision",
        "input": [
            {"type": "text", "text": summary or "Analyze the player's gameplay and provide suggestions."},
            *[{"type": "image_url", "image_url": encode_frame_to_base64(f)} for f in keyframes]
        ],
        "instructions": (
            "Return a JSON response with keys: 'crosshair', 'rotation', 'utility', "
            "'positioning', 'economy', 'insights', 'suggestions'. Each score should be 0.0-1.0."
        ),
    }

    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }

    try:
        response = await asyncio.to_thread(
            requests.post,
            "https://api.openai.com/v1/responses",
            headers=headers,
            json=payload,
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()
        output = (
            data.get("output", [{}])[0]
            .get("content", [{}])[0]
            .get("text", "No analysis returned.")
        )

        # Attempt to parse JSON
        try:
            return json.loads(output)
        except json.JSONDecodeError:
            return {"insights": output, "suggestions": []}

    except Exception as e:
        return {"error": f"OpenAI API request failed: {e}"}
