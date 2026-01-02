import cv2
import numpy as np

# Try to import easyocr, fallback to simple_ocr if not available
try:
    import easyocr
    reader = easyocr.Reader(['en'], gpu=False)
    HAS_EASYOCR = True
    print("[HUD] Using EasyOCR for text detection")
except Exception as e:
    print(f"[HUD] EasyOCR not available: {e}")
    HAS_EASYOCR = False
    try:
        from simple_ocr import detect_buy_phase_simple
        print("[HUD] Using SimpleOCR fallback")
    except ImportError:
        print("[HUD] No OCR available, using template matching only")
        from simple_ocr import detect_buy_template_matching


def detect_buy_phase(api_state=None, frame=None):
    """
    Enhanced 'BUY PHASE' detection using multiple strategies:
    1. Valorant Live API (if available)
    2. OCR on HUD region (EasyOCR or fallback)
    3. Color-based detection (fallback)
    4. Template matching (last resort)
    """

    # ---------- API-based detection ----------
    if api_state:
        try:
            phase = api_state.get("phase", "").lower()
            if "buy" in phase:
                print("[API] Buy phase detected via API")
                return True
        except:
            pass

    # ---------- OCR-based detection ----------
    if frame is None:
        return False

    # Try EasyOCR first
    if HAS_EASYOCR:
        try:
            if detect_buy_phase_easyocr(frame):
                return True
        except Exception as e:
            print(f"[HUD] EasyOCR failed: {e}")
    
    # Fallback to simple OCR
    try:
        from simple_ocr import detect_buy_phase_simple
        if detect_buy_phase_simple(frame):
            return True
    except ImportError:
        print("[HUD] SimpleOCR not available")
    
    # Last resort: enhanced template matching
    try:
        from simple_ocr import detect_buy_template_matching
        if detect_buy_template_matching(frame):
            return True
    except Exception as e:
        print(f"[HUD] Template matching failed: {e}")
    
    # Final fallback: color-based detection
    return detect_buy_phase_color_based(frame)


def detect_buy_phase_easyocr(frame):
    """Enhanced EasyOCR implementation optimized for 1536x864 resolution."""
    h, w = frame.shape[:2]
    
    print(f"[EasyOCR] Frame resolution: {w}x{h}")

    # Optimized HUD regions for 1536x864 Valorant UI
    # Based on typical BUY PHASE positioning at this resolution
    hud_regions = [
        # Primary: Top center where BUY PHASE appears (optimized for 1536x864)
        frame[int(h * 0.02):int(h * 0.15), int(w * 0.32):int(w * 0.68)],
        # Secondary: Slightly larger region for safety
        frame[int(h * 0.01):int(h * 0.18), int(w * 0.28):int(w * 0.72)],
        # Tertiary: Upper middle (alternative position)
        frame[int(h * 0.03):int(h * 0.20), int(w * 0.25):int(w * 0.75)],
    ]
    
    for i, hud_region in enumerate(hud_regions):
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(hud_region, cv2.COLOR_BGR2GRAY)

            # Multiple preprocessing approaches
            preprocessing_methods = [
                # Method 1: Original approach
                lambda g: cv2.bilateralFilter(cv2.resize(g, None, fx=1.5, fy=1.5), 11, 17, 17),
                # Method 2: Enhanced contrast
                lambda g: cv2.equalizeHist(g),
                # Method 3: Simple threshold
                lambda g: cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1],
            ]
            
            for method in preprocessing_methods:
                try:
                    processed = method(gray)
                    if method != preprocessing_methods[2]:  # Already thresholded
                        processed = cv2.threshold(processed, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
                    
                    # OCR read text
                    results = reader.readtext(processed, detail=0)
                    
                    # Check for buy phase indicators
                    text = " ".join(res for res in results if isinstance(res, str)).lower()
                    
                    # Multiple detection patterns
                    buy_phase_indicators = [
                        "buy phase",
                        "buyphase", 
                        "buy",
                        "phase",
                    ]
                    
                    for indicator in buy_phase_indicators:
                        if indicator in text.strip():
                            # Only log if we detect "buy" to reduce false positives
                            if "buy" in indicator:
                                print(f"[EasyOCR] Detected {indicator.upper()} in region {i}!")
                                print(f"[EasyOCR] Full text: '{text}'")
                            return True
                            
                except Exception as e:
                    continue
                    
        except Exception as e:
            print(f"[EasyOCR] Error processing region {i}: {e}")
            continue

    return False


def detect_buy_phase_color_based(frame):
    """
    Color-based detection for BUY PHASE optimized for 1536x864 resolution.
    Looks for characteristic yellow/white text patterns in HUD regions.
    """
    try:
        h, w = frame.shape[:2]
        print(f"[ColorDetect] Frame resolution: {w}x{h}")
        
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
            
            # Convert to HSV for better color detection
            hsv = cv2.cvtColor(hud_region, cv2.COLOR_BGR2HSV)
            
            # Look for yellow/white text (typical BUY PHASE color)
            # Yellow range
            yellow_lower = np.array([20, 100, 100])
            yellow_upper = np.array([30, 255, 255])
            yellow_mask = cv2.inRange(hsv, yellow_lower, yellow_upper)
            
            # White/light range
            white_lower = np.array([0, 0, 200])
            white_upper = np.array([180, 30, 255])
            white_mask = cv2.inRange(hsv, white_lower, white_upper)
            
            # Combine masks
            combined_mask = cv2.bitwise_or(yellow_mask, white_mask)
            
            # Calculate metrics
            total_pixels = hud_region.shape[0] * hud_region.shape[1]
            colored_pixels = cv2.countNonZero(combined_mask)
            color_ratio = colored_pixels / total_pixels
            
            # Check if we have significant colored pixels (typical for text)
            if 0.05 < color_ratio < 0.4:  # 5-40% colored pixels
                # Additional check: look for text-like patterns
                # Use edge detection to find text-like structures
                gray = cv2.cvtColor(hud_region, cv2.COLOR_BGR2GRAY)
                edges = cv2.Canny(gray, 50, 150)
                edge_density = cv2.countNonZero(edges) / total_pixels
                
                # Text typically has moderate edge density
                if 0.02 < edge_density < 0.15:
                    print(f"[ColorDetect] Potential BUY PHASE detected (color_ratio: {color_ratio:.3f}, edge_density: {edge_density:.3f})")
                    return True
                    
    except Exception as e:
        print(f"[ColorDetect] Error: {e}")
    
    return False
