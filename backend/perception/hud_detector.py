import cv2
import numpy as np

def detect_buy_phase(api_state=None, frame=None):
    """
    Detect buy phase using API if available; otherwise a visual heuristic.
    """
    if api_state:
        try:
            phase = api_state.get("phase", "").lower()
            if "buy" in phase:
                return True
        except Exception:
            pass

    if frame is not None:
        h, w = frame.shape[:2]
        # crop a top-center region where "BUY PHASE" usually appears
        y1, y2 = int(h*0.05), int(h*0.12)
        x1, x2 = int(w*0.35), int(w*0.65)
        if y2 <= y1 or x2 <= x1:
            return False
        hud = frame[y1:y2, x1:x2]
        gray = cv2.cvtColor(hud, cv2.COLOR_BGR2GRAY)
        mean = float(gray.mean())
        std = float(gray.std())
        # heuristics — tune if needed
        return (mean > 70 and std > 20)
    return False
