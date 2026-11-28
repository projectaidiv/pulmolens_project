"""تقرير HTML قابل للطباعة (Ctrl+P ثم Save as PDF). من غير أي بيانات تعريفية."""
import base64
import datetime
import io

from PIL import Image

COLORS = {"pneumonia": "#DC2626", "normal": "#16A34A", "uncertain": "#D97706"}


def _b64(img: Image.Image) -> str:
    buf = io.BytesIO()
    img.convert("RGB").save(buf, "JPEG", quality=85)
    return base64.b64encode(buf.getvalue()).decode()


def build_report(lang: str, t: dict, res: dict, original: Image.Image) -> str:
    title, desc = t["status"][res["status"]]
    color = COLORS[res["status"]]
    direction = "rtl" if lang == "ar" else "ltr"
    stamp = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    imgs = f'<figure><img src="data:image/jpeg;base64,{_b64(original)}"><figcaption>{t["orig_caption"]}</figcaption></figure>'
    if res.get("overlay") is not None:
        imgs += f'<figure><img src="data:image/jpeg;base64,{_b64(res["overlay"])}"><figcaption>{t["heat_caption"]}</figcaption></figure>'
    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="{direction}"><head><meta charset="utf-8"><title>{t["report_title"]}</title>
<style>
body{{font-family:Cairo,Tahoma,Arial,sans-serif;color:#0F172A;max-width:820px;margin:24px auto;padding:0 18px;line-height:1.8}}
h1{{font-size:1.4rem;margin:0}} .meta{{color:#64748B;font-size:.85rem;margin-bottom:14px}}
.box{{border:2px solid {color};border-radius:12px;padding:12px 16px;margin:12px 0}}
.box b{{color:{color};font-size:1.25rem}}
.imgs{{display:flex;gap:12px;flex-wrap:wrap}} figure{{margin:0;flex:1;min-width:240px}} img{{width:100%;border-radius:8px}}
figcaption{{font-size:.8rem;color:#64748B}}
.notes{{border:1px solid #CBD5E1;border-radius:10px;height:120px;padding:8px;margin-top:6px}}
.warn{{background:#EFF6FF;border:1px solid #BFDBFE;border-radius:10px;padding:8px 12px;font-size:.9rem;margin-top:14px}}
</style></head><body>
<h1>{t["report_title"]}</h1><div class="meta">{stamp} | {t["report_note"]}</div>
<div class="box"><b>{title}</b><div>{desc}</div>
<div style="margin-top:6px">{t["score_title"]}: <b>{res["p_pneumonia"] * 100:.1f}%</b> | {t["gauge_left"]}: {res["p_normal"] * 100:.1f}%</div></div>
<div class="imgs">{imgs}</div>
<h3>{t["doctor_notes"]}</h3><div class="notes"></div>
<div class="warn">{t["disclaimer"]}</div>
</body></html>"""
