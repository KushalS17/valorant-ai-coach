import torch
import numpy as np
from PIL import Image
import clip


class CLIPEmbedder:
    def __init__(self, device=None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        print(f"[CLIP] Using OpenAI CLIP on {self.device}...")
        self.model, self.preprocess = clip.load("ViT-B/32", device=self.device)

    def embed_image(self, frame_bgr):
        """Embed an image (OpenCV BGR format) using OpenAI CLIP"""
        pil = Image.fromarray(frame_bgr[:, :, ::-1])  # BGR -> RGB
        img_tensor = self.preprocess(pil).unsqueeze(0).to(self.device)
        with torch.no_grad():
            emb = self.model.encode_image(img_tensor)
            emb = emb.cpu().numpy()[0]
        # Normalize embedding
        norm = np.linalg.norm(emb)
        if norm > 0:
            emb = emb / norm
        return emb


# -------------------------------
# TEST
# -------------------------------
if __name__ == "__main__":
    import cv2
    img_path = '../sample_capture.png'
    img = cv2.imread(img_path)
    if img is None:
        raise FileNotFoundError(f"Image '{img_path}' not found!")

    embedder = CLIPEmbedder()
    vec = embedder.embed_image(img)
    print("Embedding length:", len(vec))
