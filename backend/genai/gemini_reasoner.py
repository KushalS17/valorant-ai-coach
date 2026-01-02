"""
gemini_reasoner.py
Provides Google Gemini Vision reasoning for Valorant AI Coach.
Replaces OpenAI GPT-5 Vision with Gemini Pro Vision.
"""

import os
import base64
import asyncio
import json
import requests
import cv2
from dotenv import load_dotenv
from typing import Any, List, Dict, Optional
import google.generativeai as genai

# Load .env from backend directory
backend_dir = os.path.dirname(os.path.dirname(__file__))
env_path = os.path.join(backend_dir, '.env')
load_dotenv(env_path)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise EnvironmentError("⚠️ Missing GEMINI_API_KEY in .env file!")

# Initialize Gemini
genai.configure(api_key=GEMINI_API_KEY)

# =============================================================
# Helper: Convert frame → base64
# =============================================================
def encode_frame_to_base64(frame_bgr) -> str:
    """Convert BGR frame to base64 for Gemini."""
    if frame_bgr is None:
        raise ValueError("Empty frame passed to encoder.")
    
    # Convert BGR to RGB (Gemini expects RGB)
    frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
    
    # Encode to JPEG
    _, buf = cv2.imencode(".jpg", frame_rgb, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
    b64 = base64.b64encode(buf.tobytes()).decode("utf-8")
    return b64

# =============================================================
# Ask Gemini Vision (single-round)
# =============================================================
async def ask_gemini_vision(prompt: str, keyframes_bgr: Optional[List[Any]] = None) -> str:
    """
    Async Gemini Vision query.
    Used by AutoRecorder for quick analysis.
    """
    try:
        # Initialize Gemini Pro Vision
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Prepare content parts
        content_parts = [prompt]
        
        if keyframes_bgr:
            for frame in keyframes_bgr:
                b64_image = encode_frame_to_base64(frame)
                # Gemini expects image data, not base64 string
                import PIL.Image
                import io
                
                # Convert base64 back to bytes for PIL
                img_data = base64.b64decode(b64_image)
                img = PIL.Image.open(io.BytesIO(img_data))
                content_parts.append(img)
        
        # Generate content
        response = await asyncio.to_thread(
            model.generate_content,
            content_parts,
            generation_config=genai.types.GenerationConfig(
                max_output_tokens=1024,
                temperature=0.7,
            )
        )
        
        # Check response validity
        if not response.candidates:
            return "❌ No candidates returned from Gemini"
        
        candidate = response.candidates[0]
        
        # Check finish reason
        if candidate.finish_reason.name == "SAFETY":
            return "❌ Content blocked by Gemini safety filters"
        elif candidate.finish_reason.name == "MAX_TOKENS":
            return "❌ Response exceeded max tokens"
        elif candidate.finish_reason.name == "STOP":
            # Normal completion, continue
            pass
        else:
            # Other finish reasons
            return f"❌ Gemini stopped with reason: {candidate.finish_reason.name}"
        
        response_text = response.text
        
        if not response_text or response_text.strip() == "":
            return "❌ Empty response from Gemini"
        
        return response_text
        
    except Exception as e:
        return f"[ask_gemini_vision] ❌ {e}"

# =============================================================
# Analyze multi-frame clip
# =============================================================
async def analyze_clip(frames: List[Any], summary: Optional[str] = None) -> Dict[str, Any]:
    """
    Full-clip Gemini Vision analysis with structured JSON response.
    """
    if not frames:
        return {"error": "No frames provided."}

    # Pick up to 3 keyframes
    keyframes = [frames[0]]
    if len(frames) > 2:
        keyframes.append(frames[len(frames)//2])
        keyframes.append(frames[-1])

    try:
        # Initialize Gemini Pro Vision
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Prepare content
        content_parts = [
            summary or "Analyze the player's Valorant gameplay and provide coaching suggestions."
        ]
        
        # Add images
        for frame in keyframes:
            b64_image = encode_frame_to_base64(frame)
            import PIL.Image
            import io
            
            img_data = base64.b64decode(b64_image)
            img = PIL.Image.open(io.BytesIO(img_data))
            content_parts.append(img)
        
        # Add analysis instructions
        instructions = """
        Analyze this Valorant gameplay and provide coaching feedback in JSON format with these exact keys:
        {
            "crosshair": {"score": 0.0-1.0, "issue": "description", "suggestion": "actionable tip"},
            "rotation": {"score": 0.0-1.0, "issue": "description", "suggestion": "actionable tip"},
            "utility": {"score": 0.0-1.0, "issue": "description", "suggestion": "actionable tip"},
            "positioning": {"score": 0.0-1.0, "issue": "description", "suggestion": "actionable tip"},
            "economy": {"score": 0.0-1.0, "issue": "description", "suggestion": "actionable tip"},
            "insights": ["brief insight 1", "brief insight 2"],
            "suggestions": ["actionable suggestion 1", "actionable suggestion 2", "actionable suggestion 3"]
        }
        
        Focus on:
        - Crosshair placement and headshot level
        - Movement efficiency and peek timing
        - Utility usage and effectiveness
        - Positioning relative to team and objectives
        - Economy decisions and buy patterns
        
        Provide specific, actionable advice for improvement.
        """
        
        content_parts.append(instructions)
        
        # Generate content
        response = await asyncio.to_thread(
            model.generate_content,
            content_parts,
            generation_config=genai.types.GenerationConfig(
                max_output_tokens=4096,  # Increased from 2048
                temperature=0.3,  # Lower temperature for more consistent JSON
            )
        )
        
        # Check response validity
        if not response.candidates:
            return {"error": "No candidates returned from Gemini"}
        
        candidate = response.candidates[0]
        
        # Check finish reason
        if candidate.finish_reason.name == "SAFETY":
            return {"error": "Content blocked by Gemini safety filters"}
        elif candidate.finish_reason.name == "MAX_TOKENS":
            return {"error": "Response exceeded max tokens"}
        elif candidate.finish_reason.name == "STOP":
            # Normal completion, continue
            pass
        else:
            # Other finish reasons
            return {"error": f"Gemini stopped with reason: {candidate.finish_reason.name}"}
        
        # Parse JSON response
        try:
            # Extract JSON from response text
            response_text = response.text
            
            if not response_text or response_text.strip() == "":
                return {"error": "Empty response from Gemini"}
            
            # Look for JSON block in response
            if "```json" in response_text:
                json_start = response_text.find("```json") + 7
                json_end = response_text.find("```", json_start)
                json_str = response_text[json_start:json_end].strip()
            elif "{" in response_text and "}" in response_text:
                json_start = response_text.find("{")
                json_end = response_text.rfind("}") + 1
                json_str = response_text[json_start:json_end]
            else:
                json_str = response_text
            
            parsed = json.loads(json_str)
            
            # Ensure required keys exist
            if not all(key in parsed for key in ["crosshair", "rotation", "utility"]):
                # Fallback structure if JSON is incomplete
                return {
                    "insights": [response_text],
                    "suggestions": ["Review crosshair placement", "Improve movement timing", "Use utilities more effectively"],
                    "crosshair": {"score": 0.5, "issue": "Crosshair needs improvement", "suggestion": "Keep crosshair at head level"},
                    "rotation": {"score": 0.5, "issue": "Movement can be optimized", "suggestion": "Time your peeks better"},
                    "utility": {"score": 0.5, "issue": "Utility usage limited", "suggestion": "Use utilities before entry"}
                }
            
            return parsed
            
        except json.JSONDecodeError as e:
            # Fallback if JSON parsing fails
            return {
                "insights": [response_text],
                "suggestions": ["Review crosshair placement", "Improve movement timing", "Use utilities more effectively"],
                "error": f"JSON parsing failed: {e}"
            }

    except Exception as e:
        # Fallback response when Gemini fails
        return {
            "insights": [f"AI analysis temporarily unavailable: {str(e)}"],
            "suggestions": ["Focus on crosshair placement", "Improve movement timing", "Use utilities more effectively"],
            "crosshair": {"score": 0.5, "issue": "Analysis unavailable", "suggestion": "Keep crosshair at head level"},
            "rotation": {"score": 0.5, "issue": "Analysis unavailable", "suggestion": "Time your peeks better"},
            "utility": {"score": 0.5, "issue": "Analysis unavailable", "suggestion": "Use utilities before entry"},
            "positioning": {"score": 0.5, "issue": "Analysis unavailable", "suggestion": "Play with team support"},
            "economy": {"score": 0.5, "issue": "Analysis unavailable", "suggestion": "Save for important rounds"},
            "fallback": True
        }

# =============================================================
# Legacy compatibility functions
# =============================================================
async def ask_gpt5_vision(prompt: str, keyframes_bgr: Optional[List[Any]] = None) -> str:
    """Legacy function name for compatibility."""
    return await ask_gemini_vision(prompt, keyframes_bgr)

# =============================================================
# Test Gemini connection
# =============================================================
def test_gemini_connection():
    """Test Gemini API connection."""
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        response = model.generate_content("Hello, can you see this?")
        return True, "Gemini connection successful"
    except Exception as e:
        return False, f"Gemini connection failed: {e}"

