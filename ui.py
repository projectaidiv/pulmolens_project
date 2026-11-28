"""الشكل العام (وضع فاتح فقط): CSS، الشعار، المقياس، وعناصر العرض."""
import math
from pathlib import Path

import streamlit as st

from config import APP_NAME

ASSETS = Path(__file__).parent / "assets"
LOGO_SVG = (ASSETS / "logo.svg").read_text(encoding="utf-8")

STATUS_STYLE = {  # (خلفية، لون أساسي، أيقونة)
    "pneumonia": ("#FEF2F2", "#DC2626", "!"),
    "normal": ("#F0FDF4", "#16A34A", "✓"),
    "uncertain": ("#FFFBEB", "#D97706", "?"),
}


def inject_css(lang: str) -> None:
    rtl = """
    .block-container { direction: rtl; text-align: right; }
    .stTabs [data-baseweb="tab-list"] { direction: rtl; }
    .stCheckbox, [data-testid="stToggle"] { direction: rtl; }
    """ if lang == "ar" else ""
    st.markdown(
        f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&family=Inter:wght@400;500;600;700&display=swap');
:root {{ color-scheme: light; }}
html, body, .stApp, .stMarkdown, button, label, p, li, h1, h2, h3, h4, input, textarea, summary {{
    font-family: 'Cairo', 'Inter', 'Segoe UI', Tahoma, sans-serif !important;
}}
.stApp {{ background: #FFFFFF; }}
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stHeader"] {{ display: none !important; }}
.block-container {{ max-width: 1040px; padding-top: 1rem; padding-bottom: 2rem; }}
{rtl}
.pl-top {{ display: flex; align-items: center; gap: .7rem; padding-bottom: .8rem; border-bottom: 1px solid #E5EAF3; }}
.pl-top svg {{ width: 44px; height: 44px; flex: none; }}
.pl-top .name {{ font-size: 1.35rem; font-weight: 700; color: #0F172A; line-height: 1.1; letter-spacing: .2px; }}
.pl-top .tag {{ font-size: .82rem; color: #64748B; }}
.pl-hero {{ padding: 1.6rem 0 .6rem; }}
.pl-hero h1 {{ font-size: 2rem; line-height: 1.35; margin: 0 0 .6rem; padding: 0; color: #0F172A; font-weight: 700; }}
.pl-hero p {{ max-width: 720px; color: #475569; font-size: 1.05rem; line-height: 1.9; margin: 0 0 .9rem; }}
.pl-chips {{ display: flex; flex-wrap: wrap; gap: .5rem; }}
.pl-chip {{ background: #EEF2FF; color: #2F4BD0; border-radius: 99px; padding: .25rem .8rem; font-size: .85rem; font-weight: 600; }}
.pl-steps {{ display: flex; gap: 1rem; margin: 1.2rem 0 1rem; flex-wrap: wrap; }}
.pl-step {{ display: flex; align-items: center; gap: .55rem; color: #334155; font-weight: 600; font-size: .95rem; }}
.pl-step b {{ width: 28px; height: 28px; border-radius: 50%; background: #3558E6; color: #fff; display: inline-flex; align-items: center; justify-content: center; font-size: .85rem; }}
.pl-panel {{ background: #F5F7FC; border: 1px solid #E5EAF3; border-radius: 18px; padding: 1.2rem 1.4rem; margin-bottom: 1rem; }}
.pl-panel h3 {{ margin: 0 0 .5rem; font-size: 1.1rem; color: #0F172A; padding: 0; }}
.pl-panel p {{ color: #334155; line-height: 1.9; margin: .2rem 0 .5rem; }}
.pl-panel ul, .pl-panel ol {{ margin: .3rem 0 .6rem; padding-inline-start: 1.3rem; line-height: 1.9; color: #334155; }}
.pl-verdict {{ border-radius: 18px; padding: 1.1rem 1.3rem; display: flex; gap: 1rem; align-items: flex-start; margin-bottom: .8rem; }}
.pl-verdict .ic {{ width: 42px; height: 42px; border-radius: 50%; color: #fff; font-weight: 700; font-size: 1.3rem; display: flex; align-items: center; justify-content: center; flex: none; }}
.pl-verdict .title {{ font-size: 1.3rem; font-weight: 700; }}
.pl-verdict .desc {{ margin-top: .3rem; color: #334155; line-height: 1.8; font-size: .97rem; }}
.pl-gauge {{ direction: ltr; text-align: center; background: #fff; border: 1px solid #E5EAF3; border-radius: 18px; padding: .8rem .8rem .5rem; }}
.pl-gauge .cap {{ color: #64748B; font-size: .82rem; margin-top: .2rem; direction: ltr; }}
.pl-note {{ background: #EFF6FF; border: 1px solid #BFDBFE; color: #1E3A8A; border-radius: 12px; padding: .75rem 1rem; line-height: 1.8; font-size: .93rem; margin: .8rem 0; }}
.pl-err {{ background: #FEF2F2; border: 1px solid #FECACA; color: #7F1D1D; border-radius: 12px; padding: .75rem 1rem; line-height: 1.8; margin: .8rem 0; }}
.pl-foot {{ text-align: center; color: #94A3B8; font-size: .85rem; margin-top: 2rem; padding-top: 1rem; border-top: 1px solid #E5EAF3; }}
.stButton > button, .stDownloadButton > button {{ border-radius: 12px; font-weight: 600; padding: .55rem 1.4rem; }}
[data-testid="stFileUploader"] section {{ border-radius: 16px; background: #F5F7FC; border: 1.5px dashed #A5B4FC; }}
</style>
""",
        unsafe_allow_html=True,
    )


def top(tagline: str) -> None:
    st.markdown(
        f'<div class="pl-top">{LOGO_SVG}<div><div class="name">{APP_NAME}</div><div class="tag">{tagline}</div></div></div>',
        unsafe_allow_html=True,
    )


def hero(title: str, text: str, chips) -> None:
    chips_html = "".join(f'<span class="pl-chip">{c}</span>' for c in chips)
    st.markdown(
        f'<div class="pl-hero"><h1>{title}</h1><p>{text}</p><div class="pl-chips">{chips_html}</div></div>',
        unsafe_allow_html=True,
    )


def steps(items) -> None:
    html = "".join(f'<div class="pl-step"><b>{i}</b>{s}</div>' for i, s in enumerate(items, 1))
    st.markdown(f'<div class="pl-steps">{html}</div>', unsafe_allow_html=True)


def verdict(status: str, title: str, desc: str) -> None:
    bg, fg, icon = STATUS_STYLE[status]
    st.markdown(
        f'<div class="pl-verdict" style="background:{bg}"><div class="ic" style="background:{fg}">{icon}</div>'
        f'<div><div class="title" style="color:{fg}">{title}</div><div class="desc">{desc}</div></div></div>',
        unsafe_allow_html=True,
    )


def gauge(p: float, low: float, high: float, left: str, right: str, title: str, zones: str) -> None:
    """مقياس نصف دائري: أخضر (سليم) / أصفر (غير مؤكد) / أحمر (التهاب) + مؤشر."""
    def pt(v, r=90):
        a = math.pi * (1 - v)
        return 120 + r * math.cos(a), 120 - r * math.sin(a)

    def arc(v1, v2, color):
        x1, y1 = pt(v1)
        x2, y2 = pt(v2)
        return f'<path d="M{x1:.1f} {y1:.1f} A90 90 0 0 1 {x2:.1f} {y2:.1f}" stroke="{color}" stroke-width="16" fill="none"/>'

    nx, ny = pt(max(0.0, min(1.0, p)), 66)
    svg = (
        '<svg viewBox="0 0 240 150" width="100%" style="max-width:300px">'
        + arc(0, low, "#16A34A") + arc(low, high, "#F59E0B") + arc(high, 1, "#DC2626")
        + f'<line x1="120" y1="120" x2="{nx:.1f}" y2="{ny:.1f}" stroke="#0F172A" stroke-width="4" stroke-linecap="round"/>'
        + '<circle cx="120" cy="120" r="7" fill="#0F172A"/>'
        + f'<text x="120" y="146" text-anchor="middle" font-size="22" font-weight="700" fill="#0F172A">{p * 100:.1f}%</text>'
        + f'<text x="30" y="142" text-anchor="middle" font-size="11" fill="#64748B">{left}</text>'
        + f'<text x="210" y="142" text-anchor="middle" font-size="11" fill="#64748B">{right}</text>'
        + "</svg>"
    )
    st.markdown(
        f'<div class="pl-gauge"><div style="font-weight:600;color:#334155;font-size:.95rem">{title}</div>{svg}<div class="cap">{zones}</div></div>',
        unsafe_allow_html=True,
    )


def notice(text: str, kind: str = "note") -> None:
    st.markdown(f'<div class="{"pl-note" if kind == "note" else "pl-err"}">{text}</div>', unsafe_allow_html=True)


def panel(title: str, body_html: str) -> None:
    st.markdown(f'<div class="pl-panel"><h3>{title}</h3>{body_html}</div>', unsafe_allow_html=True)


def bullets(items, tag: str = "ul") -> str:
    return f"<{tag}>" + "".join(f"<li>{i}</li>" for i in items) + f"</{tag}>"


def footer(text: str) -> None:
    st.markdown(f'<div class="pl-foot">{text}</div>', unsafe_allow_html=True)
