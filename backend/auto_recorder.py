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
    def __init__(self, broadcast_queue, temporal_model=None, frame_rate=4, valorant_api=None, save_path="recordings"):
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

    async def analyze_and_send(self, frames):
        # sends natural language feedback via genai_reasoner.analyze_clip
        try:
            feedback_text = await analyze_clip(frames)
        except Exception as e:
            feedback_text = f"Analysis failed: {e}"
        payload = {"status":"feedback_ready", "feedback": feedback_text}
        await self.broadcast_queue.put(payload)

    async def run_loop(self):
        print("[AutoRecorder] Started loop.")
        while True:
            try:
                frame = await get_frame(prefer_obs=True)
                if frame is None:
                    await asyncio.sleep(self.interval); continue

                api_state = self.get_api_state()
                is_buy = detect_buy_phase(api_state, frame)

                if is_buy:
                    if not self.in_buy_phase:
                        self.in_buy_phase = True
                        print("[AutoRecorder] Buy phase detected.")
                        if self.recording:
                            self.recording = False
                            frames_to_process = self.frames.copy()
                            self.frames = []
                            await self.broadcast_queue.put({"status":"analyzing"})
                            await self.save_video(frames_to_process)
                            await self.analyze_and_send(frames_to_process)
                else:
                    if self.in_buy_phase:
                        self.in_buy_phase = False
                        self.recording = True
                        self.frames = []
                        await self.broadcast_queue.put({"status":"recording_started"})
                        print("[AutoRecorder] Round recording started.")

                if self.recording:
                    self.frames.append(frame)

                await asyncio.sleep(self.interval)
            except Exception as e:
                print("[AutoRecorder] loop error:", e)
                await asyncio.sleep(1)
