"""
genai_reasoner.py
Provides GPT-5 Vision reasoning for Valorant AI Coach.
Compatible with OpenAI Responses API (2025+)
"""

import os
import base64
import asyncio
import json
import requests
import cv2
from dotenv import load_dotenv
from typing import Any, List, Dict, Optional

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise EnvironmentError("⚠️ Missing OPENAI_API_KEY in .env file!")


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
# Ask GPT-5 Vision (single-round)
# =============================================================
async def ask_gpt5_vision(prompt: str, keyframes_bgr: Optional[List[Any]] = None) -> str:
    """
    Async GPT-5 Vision query.
    Used by AutoRecorder for quick analysis.
    """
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
        "model": "gpt-4o-mini",  # fallback lightweight model
        "input": [{"role": "user", "content": content}],
    }

    try:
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
        return f"[ask_gpt5_vision] ❌ {e}"


# =============================================================
# Analyze multi-frame clip
# =============================================================
async def analyze_clip(frames: List[Any], summary: Optional[str] = None) -> Dict[str, Any]:
    """
    Full-clip GPT-5 Vision analysis with structured JSON response.
    """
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
            "Return a JSON response with two keys: 'insights' (brief analysis) "
            "and 'suggestions' (a list of 3 actionable tips)."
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

        # Attempt to parse JSON if GPT returns structured data
        try:
            return json.loads(output)
        except json.JSONDecodeError:
            return {"insights": output, "suggestions": []}

    except Exception as e:
        return {"error": f"OpenAI API request failed: {e}"}
