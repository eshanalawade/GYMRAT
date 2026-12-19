import base64
import html
from pathlib import Path

import streamlit as st

# Optional photo for the banner: GYMRAT/static/images/hero.jpg
HERO_IMAGE = Path(__file__).parent.parent.parent / "static" / "images" / "hero.jpg"


# Streamlit's markdown mistakes indented lines for code, so we squash
# each HTML block into one line before showing it.
def _html(block):
    st.markdown("".join(line.strip() for line in block.splitlines()), unsafe_allow_html=True)


# Reads the photo once and remembers it (cached), as text the CSS can use
@st.cache_data(show_spinner=False)
def _hero_image_data():
    if HERO_IMAGE.exists():
        return base64.b64encode(HERO_IMAGE.read_bytes()).decode()
    return ""


def render_hero():
    data = _hero_image_data()
    if data:
        # makes the photo available to the CSS as --hero-img
        st.markdown(
            f"<style>:root {{ --hero-img: url('data:image/jpeg;base64,{data}'); }}</style>",
            unsafe_allow_html=True,
        )

    _html("""
    <div class="gr-hero">
      <div class="gr-chip"><span class="gr-dot"></span>AI POSE TRACKING · LIVE</div>
      <div class="gr-title">Your webcam.<br><span class="gr-accent">Your coach.</span></div>
      <p class="gr-sub">Gymrat counts your reps and checks your form in real time, right in your browser.</p>
    </div>
    """)


def render_feature_cards():
    _html("""
    <div class="gr-cards">
      <div class="gr-card"><div class="gr-icon">🦴</div><div class="gr-card-title">33-point tracking</div><div class="gr-card-text">Watch your skeleton move live on camera.</div></div>
      <div class="gr-card"><div class="gr-icon">🔢</div><div class="gr-card-title">Auto rep counter</div><div class="gr-card-text">Five exercises, with sets and reps counted for you.</div></div>
      <div class="gr-card"><div class="gr-icon">🎯</div><div class="gr-card-title">Form checks</div><div class="gr-card-text">On-screen cues the moment your form slips.</div></div>
    </div>
    """)


def render_steps():
    _html("""
    <div class="gr-steps">
      <div class="gr-step"><b>1</b>Pick a workout</div>
      <div class="gr-step"><b>2</b>Press start</div>
      <div class="gr-step"><b>3</b>Move. We count.</div>
    </div>
    """)


def render_pills(exercise, current_set, total_sets):
    _html(
        f'<div class="gr-pills"><span class="gr-pill gr-pill-volt">{html.escape(exercise)}</span>'
        f'<span class="gr-pill">Set {current_set} of {total_sets}</span></div>'
    )


def render_coach_card(text):
    _html(f'<div class="gr-coach"><span class="gr-coach-tag">COACH</span><span>{html.escape(text)}</span></div>')