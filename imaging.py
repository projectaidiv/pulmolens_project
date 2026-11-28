"""دوال الصور (من غير TensorFlow عشان تفضل خفيفة)."""
import numpy as np
from PIL import Image, ImageOps

from config import IMG_SIZE


def to_rgb(image: Image.Image) -> Image.Image:
    """أي صورة (حتى 16-bit) -> RGB بقيم 0..255."""
    image = ImageOps.exif_transpose(image)
    if image.mode in ("I;16", "I;16B", "I;16L", "I", "F"):
        arr = np.asarray(image, dtype="float32")
        lo, hi = float(arr.min()), float(arr.max())
        arr = (arr - lo) / (hi - lo) * 255 if hi > lo else np.zeros_like(arr)
        image = Image.fromarray(arr.astype("uint8"))
    return image.convert("RGB")


def preprocess(image: Image.Image) -> np.ndarray:
    img = to_rgb(image).resize(IMG_SIZE, Image.BILINEAR)
    return np.expand_dims(np.asarray(img, dtype="float32"), axis=0)  # 0..255، التحجيم جوه الموديل


def thumb(image: Image.Image, side: int = 640) -> Image.Image:
    img = to_rgb(image)
    img.thumbnail((side, side))
    return img


def overlay_heatmap(image: Image.Image, cam: np.ndarray) -> Image.Image:
    """يرسم الخريطة الحرارية فوق الصورة (المناطق الأقوى تأثيرًا بس)."""
    base = thumb(image)
    cam_img = Image.fromarray((np.clip(cam, 0, 1) * 255).astype("uint8")).resize(base.size, Image.BICUBIC)
    c = np.asarray(cam_img, dtype="float32") / 255.0
    heat = np.stack([np.clip(3 * c, 0, 1), np.clip(3 * c - 1, 0, 1), np.clip(3 * c - 2, 0, 1)], axis=-1) * 255
    alpha = (np.clip((c - 0.25) / 0.5, 0, 1) * 0.7)[..., None]
    out = np.asarray(base, dtype="float32") * (1 - alpha) + heat * alpha
    return Image.fromarray(out.astype("uint8"))
