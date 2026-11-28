"""فلتر مبدئي بسيط (مش ذكاء اصطناعي): هل الصورة تشبه أشعة سينية؟"""
import numpy as np
from PIL import Image

from config import MAX_PIXELS, MIN_SIDE_PX
from imaging import to_rgb


def check_xray(image: Image.Image):
    """(True, None) لو مقبولة، أو (False, كود_السبب)."""
    w, h = image.size
    if min(w, h) < MIN_SIDE_PX:
        return False, "too_small"
    if w * h > MAX_PIXELS:
        return False, "too_large"
    if not 0.6 <= w / h <= 1.8:
        return False, "bad_ratio"

    small = to_rgb(image)
    small.thumbnail((256, 256))
    arr = np.asarray(small, dtype="float32")

    chroma = arr.max(axis=2) - arr.min(axis=2)  # الأشعة رمادية: الفرق بين القنوات قريب من صفر
    if chroma.mean() > 18 or (chroma > 45).mean() > 0.06:
        return False, "colorful"

    gray = arr.mean(axis=2)
    if gray.std() < 12 or np.percentile(gray, 99) - np.percentile(gray, 1) < 50:
        return False, "flat"

    # لقطات الشاشة والمستندات: نسبة كبيرة جدًا من البكسلات بنفس الدرجة بالظبط
    levels = np.bincount(np.round(gray).astype(int).ravel(), minlength=256)
    if levels.max() / gray.size > 0.5:
        return False, "not_xray"
    return True, None
