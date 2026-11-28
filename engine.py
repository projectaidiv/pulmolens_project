"""تحميل الموديل، التحليل، والخريطة الحرارية (Grad-CAM)."""
import json

import numpy as np
import streamlit as st
from PIL import Image

import config
from imaging import overlay_heatmap, preprocess


def model_status() -> str:
    """'ok' | 'missing' | 'pointer' (pointer = ملف الموديل ناقص)."""
    if not (config.MODEL_PATH.exists() and config.CONFIG_PATH.exists()):
        return "missing"
    if config.MODEL_PATH.stat().st_size < config.MIN_MODEL_BYTES:
        return "pointer"
    return "ok"


def _read_config():
    with open(config.CONFIG_PATH, encoding="utf-8") as f:
        cfg = json.load(f)
    names = [str(n).strip().lower() for n in cfg["class_names"]]
    if "pneumonia" not in names:
        raise ValueError(f"class_names must contain 'pneumonia', got {names}")
    th = cfg.get("thresholds") or {}
    high = float(th.get("pneumonia", config.DEFAULT_PNEUMONIA_THRESHOLD))
    low = float(th.get("normal", config.DEFAULT_NORMAL_THRESHOLD))
    if not 0 < low < high < 1:
        low, high = config.DEFAULT_NORMAL_THRESHOLD, config.DEFAULT_PNEUMONIA_THRESHOLD
    return names.index("pneumonia"), low, high


@st.cache_resource(show_spinner=False)
def _load():
    from tensorflow import keras  # استيراد متأخر عشان الصفحة تفتح أسرع

    model = keras.models.load_model(config.MODEL_PATH, compile=False)
    idx, low, high = _read_config()
    return model, idx, low, high


def decide(p: float, low: float, high: float) -> str:
    if p >= high:
        return "pneumonia"
    if p <= low:
        return "normal"
    return "uncertain"


def _gradcam(model, arr: np.ndarray, class_idx: int) -> np.ndarray:
    """Grad-CAM على آخر طبقة Conv في MobileNetV2 (جوه الموديل)."""
    import tensorflow as tf
    from tensorflow import keras

    # الطبقة المتداخلة اللي فيها out_relu هي MobileNetV2 (مش طبقة augmentation)
    base = next(l for l in model.layers
                if isinstance(l, keras.Model) and any(x.name == "out_relu" for x in l.layers))
    feat_model = keras.Model(base.inputs, base.get_layer("out_relu").output)
    layers = [l for l in model.layers if not isinstance(l, keras.layers.InputLayer)]
    pos = layers.index(base)
    pre, post = layers[:pos], layers[pos + 1:]

    x = tf.convert_to_tensor(arr)
    for l in pre:
        x = l(x, training=False)
    with tf.GradientTape() as tape:
        conv = feat_model(x, training=False)
        tape.watch(conv)
        y = conv
        for l in post:
            y = l(y, training=False)
        score = y[:, class_idx]
    grads = tape.gradient(score, conv)
    weights = tf.reduce_mean(grads, axis=(1, 2))
    cam = tf.nn.relu(tf.reduce_sum(conv * weights[:, None, None, :], axis=-1))[0].numpy()
    m = cam.max()
    return cam / m if m > 0 else cam


def analyze(image: Image.Image) -> dict:
    model, idx, low, high = _load()
    arr = preprocess(image)
    p = float(model.predict(arr, verbose=0)[0][idx])
    status = decide(p, low, high)
    overlay = None
    if status != "normal":  # الخريطة بتوضح مناطق الاشتباه، فمالهاش لازمة في النتيجة السليمة
        try:
            overlay = overlay_heatmap(image, _gradcam(model, arr, idx))
        except Exception:
            overlay = None  # لو فشلت الخريطة، النتيجة نفسها تفضل شغالة
    return {"p_pneumonia": p, "p_normal": 1.0 - p, "status": status,
            "low": low, "high": high, "overlay": overlay}
