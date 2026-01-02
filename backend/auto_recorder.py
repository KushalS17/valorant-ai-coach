import os
import time
import asyncio
import cv2
import torch
import requests
from capture_client import get_frame
from perception.hud_detector import detect_buy_phase
from temporal.model import TemporalLSTM
from genai.reasoner import analyze_clip

class AutoRecorder:
    def __init__(
        self,
        broadcast_queue,
        temporal_model=None,
        frame_rate=4,
        valorant_api=None,
        save_path="recordings",
        max_round_seconds=None,
    ):
        self.broadcast_queue = broadcast_queue
        self.temporal = temporal_model
        self.FR = frame_rate
        self.interval = 1.0 / frame_rate
        self.VAL_API = valorant_api
        self.save_path = save_path
        os.makedirs(save_path, exist_ok=True)
        self.recording = False
        self.frames = []
        self.in_buy_phase = False
        self.initial_buy_seen = False
        self.max_round_seconds = max_round_seconds or int(os.getenv("MAX_ROUND_SECONDS", "150"))
        self.max_round_frames = max(1, self.FR * self.max_round_seconds)

    def get_api_state(self):
        if not self.VAL_API:
            return None
        try:
            r = requests.get(self.VAL_API, verify=False, timeout=0.5)
            if r.status_code == 200:
                return r.json()
        except Exception:
            return None
        return None

    async def save_video(self, frames):
        if not frames:
            return None
        fname = os.path.join(self.save_path, f"clip_{int(time.time())}.mp4")
        h, w = frames[0].shape[:2]
        fourcc = getattr(cv2, "VideoWriter_fourcc")('m', 'p', '4', 'v')
        out = cv2.VideoWriter(fname, fourcc, self.FR, (w, h))
        for f in frames:
            out.write(f)
        out.release()
        return fname

    async def analyze_and_send(self, frames, round_id=None):
        """Run GenAI analysis and push a structured payload to the queue."""
        metadata = {
            "frames_count": len(frames),
            "round": round_id,
            "source": "live",
            "captured_at": int(time.time())
        }
        try:
            analysis = await analyze_clip(frames)
        except Exception as e:
            analysis = {"error": f"Analysis failed: {e}"}

        if not isinstance(analysis, dict):
            analysis = {"insights": [str(analysis)]}

        feedback_payload = {**analysis, **{k: v for k, v in metadata.items() if v is not None}}
        payload = {"status": "feedback_ready", "feedback": feedback_payload}
        await self.broadcast_queue.put(payload)

    async def run_loop(self):
        print("[AutoRecorder] Started loop.")
        frame_count = 0
        while True:
            try:
                frame = await get_frame(prefer_obs=True)
                frame_count += 1
                
                if frame is None:
                    print(f"[AutoRecorder] No frame captured (attempt {frame_count})")
                    await asyncio.sleep(self.interval)
                    continue
                
                if frame_count % 10 == 0:  # Log every 10 frames
                    print(f"[AutoRecorder] Captured frame #{frame_count}, recording: {self.recording}, buy_phase: {self.in_buy_phase}")

                api_state = self.get_api_state()
                is_buy = detect_buy_phase(api_state=api_state, frame=frame)

                if is_buy:
                    if not self.in_buy_phase:
                        self.in_buy_phase = True
                        print("[AutoRecorder] 🛒 Buy phase detected")
                        if not self.initial_buy_seen:
                            self.initial_buy_seen = True
                            await self.broadcast_queue.put({"status": "buy_phase_detected", "phase": "initial"})
                            self.frames = []
                        elif self.recording:
                            self.recording = False
                            frames_to_process = self.frames.copy()
                            self.frames = []
                            await self.broadcast_queue.put({"status":"analyzing"})
                            print(f"[AutoRecorder] Processing {len(frames_to_process)} frames for analysis")
                            await self.save_video(frames_to_process)
                            await self.analyze_and_send(frames_to_process)
                else:
                    if self.in_buy_phase:
                        self.in_buy_phase = False
                        if self.initial_buy_seen and not self.recording:
                            self.recording = True
                            self.frames = []
                            await self.broadcast_queue.put({"status":"recording_started"})
                            print("[AutoRecorder] 🎮 Round recording started")
                    elif not self.recording and self.initial_buy_seen:
                        # Avoid recording before the very first buy phase is seen
                        pass

                if self.recording:
                    self.frames.append(frame)
                    if len(self.frames) > self.max_round_frames:
                        # Keep only the latest frames to reduce latency and memory usage
                        excess = len(self.frames) - self.max_round_frames
                        if excess > 0:
                            self.frames = self.frames[excess:]
                    if len(self.frames) % 20 == 0:
                        print(f"[AutoRecorder] Recording: {len(self.frames)} frames captured")

                await asyncio.sleep(self.interval)
            except Exception as e:
                print(f"[AutoRecorder] loop error: {e}")
                await asyncio.sleep(1)
