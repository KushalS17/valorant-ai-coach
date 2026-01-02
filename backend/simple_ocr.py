"""
simple_ocr.py
Simplified OCR solution using pytesseract instead of easyocr.
Fallback for systems where easyocr installation fails.
"""

import cv2
import numpy as np
import os

try:
    import pytesseract
    HAS_TESSERACT = True
    # Set tesseract path (adjust if needed)
    if os.name == 'nt':  # Windows
        tesseract_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        if os.path.exists(tesseract_path):
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
except ImportError:
    HAS_TESSERACT = False
    print("[SimpleOCR] ⚠️ pytesseract not installed. OCR disabled.")

def detect_buy_phase_simple(frame=None):
    """
    Enhanced simplified buy phase detection optimized for 1536x864 resolution.
    Fallback when easyocr is not available.
    """
    if frame is None:
        return False
    
    if not HAS_TESSERACT:
        # Fallback: Use template matching for "BUY" text
        return detect_buy_template_matching(frame)
    
    h, w = frame.shape[:2]
    print(f"[SimpleOCR] Frame resolution: {w}x{h}")
    
    # Optimized HUD regions for 1536x864 Valorant UI
    # More precise regions based on actual BUY PHASE positioning
    regions = [
        # Primary: Exact BUY PHASE location for 1536x864
        (int(h * 0.02), int(h * 0.15), int(w * 0.32), int(w * 0.68)),
        # Secondary: Slightly larger safety region
        (int(h * 0.01), int(h * 0.18), int(w * 0.28), int(w * 0.72)),
        # Tertiary: Upper middle alternative
        (int(h * 0.03), int(h * 0.20), int(w * 0.25), int(w * 0.75)),
    ]
    
    for y1, y2, x1, x2 in regions:
        try:
            hud_region = frame[y1:y2, x1:x2]
            
            # Multiple preprocessing approaches
            preprocessing_methods = [
                # Method 1: Original approach
                lambda g: cv2.bilateralFilter(g, 11, 17, 17),
                # Method 2: Enhanced contrast
                lambda g: cv2.equalizeHist(g),
                # Method 3: No preprocessing
                lambda g: g,
            ]
            
            for method in preprocessing_methods:
                try:
                    # Preprocess
                    gray = cv2.cvtColor(hud_region, cv2.COLOR_BGR2GRAY)
                    processed = method(gray)
                    
                    # Threshold
                    processed = cv2.threshold(processed, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
                    
                    # OCR with multiple configurations
                    configs = [
                        '--psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz ',
                        '--psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz ',
                        '--psm 8 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz ',
                    ]
                    
                    for config in configs:
                        try:
                            text = pytesseract.image_to_string(processed, config=config)
                            
                            # Multiple detection patterns - require "buy" to avoid false positives
                            buy_phase_indicators = [
                                "buy phase",
                                "buyphase", 
                                "buy",
                            ]
                            
                            text_lower = text.lower().strip()
                            for indicator in buy_phase_indicators:
                                if indicator in text_lower:
                                    print(f"[SimpleOCR] Detected {indicator.upper()}!")
                                    print(f"[SimpleOCR] Full text: '{text.strip()}'")
                                    return True
                                    
                        except Exception as e:
                            continue
                            
                except Exception as e:
                    continue
                    
        except Exception as e:
            continue
    
    # If all OCR fails, try template matching
    print("[SimpleOCR] OCR failed, trying template matching")
    return detect_buy_template_matching(frame)

def detect_buy_template_matching(frame):
    """
    Enhanced template matching approach optimized for 1536x864 resolution.
    Used when OCR is not available.
    """
    try:
        h, w = frame.shape[:2]
        print(f"[TemplateMatch] Frame resolution: {w}x{h}")
        
        # Optimized HUD regions for 1536x864 Valorant UI
        regions = [
            # Primary: Exact BUY PHASE location for 1536x864
            (int(h * 0.02), int(h * 0.15), int(w * 0.32), int(w * 0.68)),
            # Secondary: Slightly larger safety region
            (int(h * 0.01), int(h * 0.18), int(w * 0.28), int(w * 0.72)),
            # Tertiary: Upper middle alternative
            (int(h * 0.03), int(h * 0.20), int(w * 0.25), int(w * 0.75)),
        ]
        
        for y1, y2, x1, x2 in regions:
            hud_region = frame[y1:y2, x1:x2]
            
            # Convert to grayscale
            gray = cv2.cvtColor(hud_region, cv2.COLOR_BGR2GRAY)
            
            # Multiple detection strategies
            
            # Strategy 1: Brightness-based detection
            mean_brightness = np.mean(gray)
            std_brightness = np.std(gray)
            
            # "BUY PHASE" typically appears as bright text
            if mean_brightness > 180 and std_brightness > 25:
                # Additional check: look for text-like patterns
                white_pixels = np.sum(gray > 200)
                total_pixels = gray.size
                white_ratio = white_pixels / total_pixels
                
                # Text typically has 8-35% white pixels in this region
                if 0.08 < white_ratio < 0.35:
                    # Check for text patterns using contour analysis
                    contours, _ = cv2.findContours(gray, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                    
                    # Count contours that look like characters
                    char_like_contours = 0
                    for contour in contours:
                        area = cv2.contourArea(contour)
                        if 50 < area < 2000:  # Character-sized areas
                            x, y, w, h = cv2.boundingRect(contour)
                            aspect_ratio = w / h if h > 0 else 0
                            # Characters typically have aspect ratios between 0.2 and 2.0
                            if 0.2 < aspect_ratio < 2.0:
                                char_like_contours += 1
                    
                    # If we found multiple character-like contours, it's likely text
                    if char_like_contours >= 3:
                        print(f"[TemplateMatch] BUY PHASE detected via contour analysis!")
                        print(f"[TemplateMatch] Brightness: {mean_brightness:.1f}, White ratio: {white_ratio:.3f}, Contours: {char_like_contours}")
                        return True
            
            # Strategy 2: Edge-based detection
            edges = cv2.Canny(gray, 50, 150)
            edge_density = np.sum(edges > 0) / edges.size
            
            # Text typically has moderate edge density
            if 0.03 < edge_density < 0.2:
                # Combine with brightness check
                if mean_brightness > 150:
                    print(f"[TemplateMatch] BUY PHASE detected via edge analysis!")
                    print(f"[TemplateMatch] Edge density: {edge_density:.3f}, Brightness: {mean_brightness:.1f}")
                    return True
                    
    except Exception as e:
        print(f"[TemplateMatch] Error: {e}")
    
    return False

def install_tesseract_instructions():
    """Return instructions for installing tesseract if needed."""
    if HAS_TESSERACT:
        return "✅ Tesseract is available"
    
    return """
📦 Install Tesseract for OCR:

Windows:
1. Download from: https://github.com/UB-Mannheim/tesseract/wiki
2. Install with language data (English)
3. Add to PATH or set pytesseract.pytesseract.tesseract_cmd

Alternative (no OCR):
The system will use template matching as fallback.
"""
