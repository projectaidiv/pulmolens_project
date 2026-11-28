"""الموقع الرئيسي — شغّله بالأمر:  streamlit run app.py"""
import streamlit as st
from PIL import Image

import ui
from config import APP_NAME
from engine import analyze, model_status
from imaging import thumb
from medical import INFO
from report import build_report
from texts import TEXTS
from validate import check_xray

st.set_page_config(
    page_title=f"{APP_NAME} | Chest X-ray",
    page_icon=Image.open(ui.ASSETS / "logo.png"),
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------- اللغة ----------------
head_l, head_r = st.columns([4, 1.6])
with head_r:
    choice = st.segmented_control("lang", ["العربية", "English"], default="العربية",
                                  key="lang_choice", label_visibility="collapsed")
lang = "en" if choice == "English" else "ar"
t = TEXTS[lang]
ui.inject_css(lang)
with head_l:
    ui.top(t["tagline"])


def analyze_tab():
    state = model_status()
    if state != "ok":
        ui.notice(t["model_missing"] if state == "missing" else t["model_pointer"], "err")
        return

    ui.steps(t["steps"])
    st.caption(t["tips"])
    uploaded = st.file_uploader(t["upload_label"], type=["jpg", "jpeg", "png"], help=t["upload_help"])

    image, file_key = None, None
    if uploaded is not None:
        try:
            image = Image.open(uploaded)
            image.load()
            file_key = f"{uploaded.name}-{uploaded.size}"
        except Exception:
            ui.notice(f"<b>{t['rejected_title']}</b><br>{t['rejected']['unreadable']}", "err")
            image = None
    if image is None:
        st.caption(t["result_wait"])
        return

    if st.button(t["analyze_btn"], type="primary", use_container_width=True):
        ok, reason = check_xray(image)
        if not ok:
            st.session_state["result"] = {"key": file_key, "rejected": reason}
        else:
            with st.spinner(t["analyzing"]):
                try:
                    st.session_state["result"] = {"key": file_key, **analyze(image)}
                except Exception:
                    st.session_state["result"] = {"key": file_key, "load_error": True}

    res = st.session_state.get("result")
    if not res or res.get("key") != file_key:
        st.caption(t["result_press"])
        st.image(thumb(image), caption=t["orig_caption"], width=360)
        return
    if res.get("load_error"):
        ui.notice(t["load_error"], "err")
        return
    if res.get("rejected"):
        ui.notice(f"<b>{t['rejected_title']}</b><br>{t['rejected'][res['rejected']]}", "err")
        return

    col_img, col_res = st.columns([1.15, 1], gap="large")
    with col_img:
        has_heat = res["overlay"] is not None
        if has_heat:
            show = st.toggle(t["show_heat"], value=True, key="heat_on")
            if show:
                st.image(res["overlay"], caption=t["heat_caption"], use_container_width=True)
            else:
                st.image(thumb(image), caption=t["orig_caption"], use_container_width=True)
        else:
            st.image(thumb(image), caption=t["orig_caption"], use_container_width=True)
            if res["status"] == "normal":
                st.caption(t["no_heat_normal"])
    with col_res:
        title, desc = t["status"][res["status"]]
        ui.verdict(res["status"], title, desc)
        ui.gauge(res["p_pneumonia"], res["low"], res["high"], t["gauge_left"], t["gauge_right"],
                 t["score_title"], t["zones"])
        st.download_button(t["download_btn"], data=build_report(lang, t, res, thumb(image)).encode("utf-8"),
                           file_name="pulmolens_report.html", mime="text/html", use_container_width=True)
        ui.notice(t["disclaimer"])

    info = INFO[lang]
    with st.expander(t["info_title"]):
        st.markdown(f'<p>{info["what"]}</p>', unsafe_allow_html=True)
        c1, c2 = st.columns(2, gap="large")
        c1.markdown(f'**{t["symptoms_title"]}**' + ui.bullets(info["symptoms"]), unsafe_allow_html=True)
        c2.markdown(f'**{t["when_title"]}**' + ui.bullets(info["when"]), unsafe_allow_html=True)
        st.markdown(f'**{t["treat_title"]}**<p>{info["treatment"]}</p>', unsafe_allow_html=True)


def about_tab():
    ui.panel(t["about_title"], f'<p>{t["about_intro"]}</p>')
    ui.panel(t["how_title"], ui.bullets(t["how_steps"], "ol"))
    ui.panel(t["data_title"], f'<p>{t["data_text"]}</p>')
    ui.panel(t["limits_title"], ui.bullets(t["limits"]))
    ui.notice(t["disclaimer"])


ui.hero(t["hero_title"], t["hero_text"], t["chips"])
tab1, tab2 = st.tabs([t["tab_analyze"], t["tab_about"]])
with tab1:
    analyze_tab()
with tab2:
    about_tab()
ui.footer(t["footer"])
