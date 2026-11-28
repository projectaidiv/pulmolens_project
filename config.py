"""إعدادات المشروع."""
from pathlib import Path

APP_NAME = "PulmoLens"

BASE_DIR = Path(__file__).parent
MODEL_PATH = BASE_DIR / "model" / "pneumonia_model.keras"
CONFIG_PATH = BASE_DIR / "model" / "model_config.json"  # فيه أسماء الفئات + حدود القرار (بتتحسب في التدريب)

IMG_SIZE = (224, 224)
MIN_MODEL_BYTES = 1_000_000  # أصغر من كده = ملف مؤشر Git-LFS مش موديل حقيقي

# تُستخدم فقط لو model_config.json مفيهوش حدود
DEFAULT_PNEUMONIA_THRESHOLD = 0.70
DEFAULT_NORMAL_THRESHOLD = 0.30

# فحص الصورة
MIN_SIDE_PX = 128
MAX_PIXELS = 40_000_000
