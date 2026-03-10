"""
JobMatch — Terminal Editorial Edition
Run: streamlit run interactive_app.py
"""

import re, warnings
from datetime import datetime, timedelta, timezone

import requests
import streamlit as st
from jobspy import scrape_jobs

warnings.filterwarnings("ignore")

st.set_page_config(
    page_title="JobMatch",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────────────────────────────────────
# DESIGN SYSTEM — Terminal Editorial
# Palette: obsidian bg · amber gold accent · warm off-white text
# Fonts  : Bebas Neue (scores) · Crimson Pro (headings) · Outfit (body) · JetBrains Mono (data)
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Crimson+Pro:ital,wght@0,300;0,400;0,600;1,400&family=Outfit:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">

<style>
:root {
    --bg:         #07080d;
    --surface:    #0d0f18;
    --surface-2:  #131620;
    --surface-3:  #191d2c;
    --border:     #1e2338;
    --border-2:   #262b42;
    --accent:     #e8a427;
    --accent-2:   #f5c76e;
    --accent-dim: rgba(232,164,39,.12);
    --text:       #e8e2d8;
    --text-2:     #8892aa;
    --text-3:     #4a5068;
    --green:      #22d17a;
    --amber:      #f5a623;
    --red:        #ff5c5c;
    --font-display: 'Bebas Neue', sans-serif;
    --font-heading: 'Crimson Pro', Georgia, serif;
    --font-body:    'Outfit', sans-serif;
    --font-mono:    'JetBrains Mono', 'Fira Code', monospace;
    --radius:     10px;
    --card-radius: 14px;
}

*, *::before, *::after { box-sizing: border-box; margin: 0; }

html, body, .stApp {
    background: var(--bg) !important;
    color: var(--text) !important;
    font-family: var(--font-body) !important;
}

/* Subtle dot-grid texture */
.stApp::before {
    content: '';
    position: fixed; inset: 0;
    background-image: radial-gradient(circle, #ffffff08 1px, transparent 1px);
    background-size: 28px 28px;
    pointer-events: none;
    z-index: 0;
}

/* Hide Streamlit chrome */
#MainMenu, footer, header, .stDeployButton { visibility: hidden; display: none; }
section[data-testid="stSidebar"] { display: none; }

/* Remove default padding */
.block-container {
    padding: 0 !important;
    max-width: 100% !important;
}

/* ──────────────────── NAVBAR ──────────────────── */
.nav {
    position: sticky; top: 0; z-index: 200;
    background: rgba(7,8,13,.92);
    backdrop-filter: blur(16px);
    border-bottom: 1px solid var(--border);
    padding: .9rem 2.5rem;
    display: flex; align-items: center; gap: 1.2rem;
}
.nav-wordmark {
    font-family: var(--font-display);
    font-size: 1.6rem; letter-spacing: 2px;
    color: var(--accent); line-height: 1;
}
.nav-dot { color: var(--text-3); font-size: .9rem; }
.nav-tagline {
    font-family: var(--font-body);
    font-size: .78rem; color: var(--text-2);
    font-weight: 300; letter-spacing: .3px;
}
.nav-right { margin-left: auto; display: flex; align-items: center; gap: .8rem; }
.nav-pill {
    background: var(--surface-2); border: 1px solid var(--border);
    border-radius: 20px; padding: .28rem .9rem;
    font-size: .72rem; color: var(--text-2); font-family: var(--font-mono);
}

/* ──────────────────── STEPPER ──────────────────── */
.stepper-wrap {
    display: flex; align-items: center; justify-content: center;
    padding: 2.4rem 2rem 0; gap: 0;
}
.st-node { display: flex; flex-direction: column; align-items: center; }
.st-circle {
    width: 36px; height: 36px;
    border: 1.5px solid var(--border-2);
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-family: var(--font-mono); font-size: .8rem; font-weight: 600;
    color: var(--text-3); background: var(--surface);
    transition: all .3s; position: relative; z-index: 2;
}
.st-circle.active {
    border-color: var(--accent); color: var(--bg);
    background: var(--accent);
    box-shadow: 0 0 0 4px var(--accent-dim), 0 0 20px rgba(232,164,39,.25);
    animation: ringPulse 2.4s infinite;
}
.st-circle.done {
    border-color: var(--green); color: var(--green);
    background: rgba(34,209,122,.1);
}
.st-label {
    font-size: .68rem; margin-top: .5rem;
    color: var(--text-3); font-weight: 500; letter-spacing: .5px;
    text-transform: uppercase;
}
.st-label.active { color: var(--accent); }
.st-label.done   { color: var(--green); }
.st-line {
    width: 72px; height: 1px;
    background: var(--border);
    margin-bottom: 1.4rem; flex-shrink: 0;
}
.st-line.done { background: var(--green); }
@keyframes ringPulse {
    0%, 100% { box-shadow: 0 0 0 4px var(--accent-dim), 0 0 20px rgba(232,164,39,.2); }
    50%       { box-shadow: 0 0 0 8px var(--accent-dim), 0 0 30px rgba(232,164,39,.35); }
}

/* ──────────────────── PAGE WRAPPERS ──────────────────── */
.page { max-width: 640px; margin: 2.5rem auto; padding: 0 1.2rem; }
.page-wide { max-width: 1080px; margin: 2rem auto; padding: 0 1.5rem; }

/* ──────────────────── STEP CARDS ──────────────────── */
.step-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--card-radius);
    padding: 2.4rem 2.2rem 2rem;
    margin-bottom: 1.2rem;
    position: relative; overflow: hidden;
}
.step-card::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, var(--accent) 0%, transparent 70%);
}
.step-eyebrow {
    font-family: var(--font-mono);
    font-size: .68rem; color: var(--accent);
    letter-spacing: 2px; text-transform: uppercase;
    margin-bottom: .6rem;
}
.step-title {
    font-family: var(--font-heading);
    font-size: 2rem; font-weight: 600; color: var(--text);
    line-height: 1.15; margin-bottom: .5rem;
}
.step-sub {
    font-size: .88rem; color: var(--text-2);
    font-weight: 300; line-height: 1.6;
}
.step-num {
    position: absolute; top: 1.5rem; right: 1.8rem;
    font-family: var(--font-display);
    font-size: 5rem; color: var(--border);
    line-height: 1; pointer-events: none; user-select: none;
}

/* ──────────────────── RESUME TEXTAREA ──────────────────── */
/* Dark editor: mid-tone bg so BOTH black-text and white-text pastes are readable */
div[data-testid="stTextArea"] textarea {
    background: #1a1d2e !important;
    color: #d4cfc8 !important;
    border: 1.5px solid var(--border-2) !important;
    border-radius: var(--radius) !important;
    font-family: var(--font-mono) !important;
    font-size: .82rem !important;
    line-height: 1.7 !important;
    caret-color: var(--accent) !important;
    transition: border .2s, box-shadow .2s !important;
    padding: 1rem 1.1rem !important;
}
div[data-testid="stTextArea"] textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(232,164,39,.15) !important;
    outline: none !important;
}
div[data-testid="stTextArea"] textarea::placeholder {
    color: #3d4260 !important;
    font-style: italic;
}

/* ──────────────────── SKILL CHIPS ──────────────────── */
.skill-row { display: flex; flex-wrap: wrap; gap: .38rem; margin-top: .9rem; }
.skill-chip {
    background: var(--accent-dim);
    border: 1px solid rgba(232,164,39,.35);
    color: var(--accent-2);
    border-radius: 4px; padding: .2rem .6rem;
    font-family: var(--font-mono); font-size: .72rem; font-weight: 600;
    letter-spacing: .3px;
    animation: fadeIn .3s ease both;
}
@keyframes fadeIn { from { opacity:0; transform:translateY(4px); } to { opacity:1; transform:none; } }
.skill-count {
    font-family: var(--font-mono); font-size: .7rem;
    color: var(--text-3); margin-bottom: .35rem; letter-spacing: .5px;
}

/* ──────────────────── RADIO → OPTION TILES ──────────────────── */
div[data-testid="stRadio"] { margin: 0 !important; }
div[data-testid="stRadio"] > div {
    display: flex !important; flex-direction: column !important; gap: .5rem !important;
}
div[data-testid="stRadio"] label {
    background: var(--surface-2) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: var(--radius) !important;
    padding: .9rem 1.1rem !important;
    cursor: pointer !important;
    transition: all .15s !important;
    display: flex !important; align-items: center !important;
}
div[data-testid="stRadio"] label:hover {
    border-color: rgba(232,164,39,.5) !important;
    background: rgba(232,164,39,.05) !important;
}
div[data-testid="stRadio"] label:has(input:checked) {
    border-color: var(--accent) !important;
    background: var(--accent-dim) !important;
    box-shadow: inset 3px 0 0 var(--accent) !important;
}
div[data-testid="stRadio"] label p {
    color: var(--text) !important; font-size: .9rem !important;
    font-family: var(--font-body) !important;
}
div[data-testid="stRadio"] [data-testid="stMarkdownContainer"] p {
    font-size: .9rem !important; font-weight: 500 !important;
}

/* ──────────────────── TEXT INPUT ──────────────────── */
div[data-testid="stTextInput"] input {
    background: var(--surface-2) !important;
    border: 1.5px solid var(--border-2) !important;
    border-radius: var(--radius) !important;
    color: var(--text) !important;
    font-family: var(--font-body) !important;
    font-size: .88rem !important;
    padding: .6rem 1rem !important;
}
div[data-testid="stTextInput"] input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(232,164,39,.12) !important;
}
div[data-testid="stTextInput"] input::placeholder { color: var(--text-3) !important; }
div[data-testid="stTextInput"] input:disabled {
    opacity: .3 !important; cursor: not-allowed !important;
}

/* ──────────────────── SELECT SLIDER ──────────────────── */
div[data-testid="stSlider"] [data-testid="stThumbValue"],
div[data-testid="stSlider"] [aria-valuetext] { color: var(--accent) !important; }
div[data-testid="stSlider"] [data-baseweb="slider"] > div > div:first-child {
    background: var(--border) !important;
}
div[data-testid="stSlider"] [data-baseweb="slider"] > div > div:nth-child(2) {
    background: var(--accent) !important;
}
div[data-testid="stSlider"] [data-baseweb="thumb"] {
    background: var(--accent) !important;
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 4px var(--accent-dim) !important;
}
div[data-testid="stSelectSlider"] [data-baseweb="slider"] > div > div:nth-child(2) {
    background: var(--accent) !important;
}

/* ──────────────────── SELECT BOX ──────────────────── */
div[data-testid="stSelectbox"] > div > div {
    background: var(--surface-2) !important;
    border: 1.5px solid var(--border-2) !important;
    border-radius: var(--radius) !important;
    color: var(--text) !important;
}
div[data-testid="stSelectbox"] svg { fill: var(--text-3) !important; }

/* ──────────────────── BUTTONS ──────────────────── */
div[data-testid="stButton"] > button {
    font-family: var(--font-body) !important;
    font-weight: 600 !important;
    font-size: .88rem !important;
    border-radius: var(--radius) !important;
    letter-spacing: .3px !important;
    transition: all .18s !important;
}
div[data-testid="stButton"] > button[kind="primary"] {
    background: var(--accent) !important;
    color: #000 !important;
    border: none !important;
    box-shadow: 0 2px 12px rgba(232,164,39,.35) !important;
}
div[data-testid="stButton"] > button[kind="primary"]:hover {
    background: var(--accent-2) !important;
    box-shadow: 0 4px 20px rgba(232,164,39,.55) !important;
    transform: translateY(-1px) !important;
}
div[data-testid="stButton"] > button:not([kind="primary"]) {
    background: var(--surface-2) !important;
    border: 1.5px solid var(--border-2) !important;
    color: var(--text-2) !important;
}
div[data-testid="stButton"] > button:not([kind="primary"]):hover {
    border-color: var(--accent) !important;
    color: var(--accent) !important;
}

/* ──────────────────── PROGRESS BAR ──────────────────── */
div[data-testid="stProgressBar"] > div {
    background: var(--surface-2) !important; border-radius: 4px !important;
}
div[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(90deg, var(--accent), var(--accent-2)) !important;
    border-radius: 4px !important;
    transition: width .4s ease !important;
}

/* ──────────────────── CAPTIONS / LABELS ──────────────────── */
div[data-testid="stCaptionContainer"] p {
    color: var(--text-3) !important;
    font-size: .76rem !important;
    font-family: var(--font-mono) !important;
}
label[data-testid="stWidgetLabel"] {
    color: var(--text-2) !important;
    font-size: .82rem !important;
    font-weight: 500 !important;
    letter-spacing: .3px !important;
}

/* ──────────────────── ALERTS ──────────────────── */
div[data-testid="stAlert"] {
    background: rgba(255,92,92,.08) !important;
    border: 1px solid rgba(255,92,92,.3) !important;
    border-radius: var(--radius) !important;
    color: #ffaaaa !important;
}
div[data-testid="stAlert"][data-baseweb="notification"][kind="info"] {
    background: var(--accent-dim) !important;
    border-color: rgba(232,164,39,.3) !important;
    color: var(--accent-2) !important;
}

/* ──────────────────── SALARY DISPLAY ──────────────────── */
.salary-big {
    text-align: center;
    padding: 1.6rem 1rem;
    background: linear-gradient(135deg, rgba(232,164,39,.06) 0%, rgba(245,199,110,.03) 100%);
    border: 1px solid rgba(232,164,39,.2);
    border-radius: var(--card-radius);
    margin: .6rem 0 .9rem;
    position: relative; overflow: hidden;
}
.salary-big::before {
    content: ''; position: absolute;
    top: 0; left: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, var(--accent), transparent);
}
.salary-number {
    font-family: var(--font-display);
    font-size: 3.5rem; letter-spacing: 2px;
    color: var(--accent); line-height: 1;
}
.salary-sub {
    font-size: .78rem; color: var(--text-3);
    margin-top: .4rem; font-family: var(--font-mono);
    letter-spacing: .5px; text-transform: uppercase;
}
.salary-tier {
    display: inline-block; margin-top: .5rem;
    background: var(--accent-dim); border: 1px solid rgba(232,164,39,.3);
    border-radius: 4px; padding: .2rem .7rem;
    font-size: .7rem; color: var(--accent-2);
    font-family: var(--font-mono); letter-spacing: 1px; text-transform: uppercase;
}

/* ──────────────────── RESULTS HEADER ──────────────────── */
.results-band {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--card-radius);
    padding: 2rem 2.2rem 1.8rem;
    margin-bottom: 1.4rem;
    position: relative; overflow: hidden;
}
.results-band::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 3px;
    background: linear-gradient(90deg, var(--accent) 0%, var(--accent-2) 50%, transparent 100%);
}
.results-eyebrow {
    font-family: var(--font-mono); font-size: .68rem;
    color: var(--accent); letter-spacing: 2px; text-transform: uppercase;
    margin-bottom: .4rem;
}
.results-title {
    font-family: var(--font-heading);
    font-size: 2.2rem; font-weight: 600;
    color: var(--text); line-height: 1.1; margin-bottom: .3rem;
}
.results-meta {
    font-size: .82rem; color: var(--text-3);
    font-family: var(--font-mono);
}
.stats-grid {
    display: flex; gap: 2.5rem; margin-top: 1.4rem;
    flex-wrap: wrap; padding-top: 1.2rem;
    border-top: 1px solid var(--border);
}
.stat {
    display: flex; flex-direction: column; gap: .2rem;
}
.stat-n {
    font-family: var(--font-display);
    font-size: 2.8rem; line-height: 1; letter-spacing: 1px;
}
.stat-l {
    font-family: var(--font-mono); font-size: .65rem;
    letter-spacing: 1.5px; text-transform: uppercase; color: var(--text-3);
}

/* ──────────────────── JOB CARD ──────────────────── */
.jcard {
    background: var(--surface);
    border: 1px solid var(--border);
    border-left: 3px solid var(--border);
    border-radius: var(--card-radius);
    padding: 1.4rem 1.5rem 1.2rem;
    margin-bottom: .8rem;
    position: relative;
    transition: border-color .2s, box-shadow .2s, transform .15s;
    animation: cardIn .35s ease both;
}
@keyframes cardIn {
    from { opacity: 0; transform: translateY(8px); }
    to   { opacity: 1; transform: none; }
}
.jcard:hover {
    border-left-color: var(--accent) !important;
    box-shadow: 0 4px 24px rgba(0,0,0,.4), -2px 0 0 var(--accent);
    transform: translateX(2px);
}
.jcard.great { border-left-color: var(--green); }
.jcard.good  { border-left-color: var(--amber); }

.jcard-inner { display: flex; gap: 1rem; align-items: flex-start; }

/* Company square */
.co-sq {
    width: 48px; height: 48px; border-radius: 8px;
    display: flex; align-items: center; justify-content: center;
    font-family: var(--font-display); font-size: 1.2rem; color: #fff;
    flex-shrink: 0; letter-spacing: 1px; position: relative;
}
.co-sq::after {
    content: ''; position: absolute; inset: 0;
    border-radius: 8px;
    background: linear-gradient(135deg, rgba(255,255,255,.15) 0%, transparent 60%);
}

.jcard-body { flex: 1; min-width: 0; }
.jcard-title {
    font-family: var(--font-heading);
    font-size: 1.15rem; font-weight: 600;
    color: var(--text); line-height: 1.25; margin-bottom: .18rem;
}
.jcard-company {
    font-size: .85rem; font-weight: 600; color: var(--text-2); margin-bottom: .35rem;
}
.jcard-meta {
    display: flex; flex-wrap: wrap; gap: .5rem; align-items: center;
}
.meta-txt {
    font-family: var(--font-mono); font-size: .72rem; color: var(--text-3);
}

/* Score ring (right) */
.score-col {
    display: flex; flex-direction: column; align-items: center;
    flex-shrink: 0; min-width: 60px;
}
.score-n {
    font-family: var(--font-display);
    font-size: 2.8rem; line-height: 1; letter-spacing: 1px;
}
.score-l {
    font-family: var(--font-mono); font-size: .55rem;
    letter-spacing: 1.5px; text-transform: uppercase; margin-top: .1rem;
}

/* Match bar */
.mbar-bg { height: 3px; background: var(--border); border-radius: 2px; margin: .8rem 0 .6rem; }
.mbar-fill { height: 100%; border-radius: 2px; transition: width .8s cubic-bezier(.4,0,.2,1); }

/* Badge */
.bd {
    display: inline-flex; align-items: center; gap: .2rem;
    border-radius: 4px; padding: .16rem .5rem;
    font-family: var(--font-mono); font-size: .65rem; font-weight: 600;
    border: 1px solid; letter-spacing: .3px;
}
.bd-remote   { color: #a78bfa; border-color: rgba(167,139,250,.35); background: rgba(167,139,250,.08); }
.bd-onsite   { color: #60a5fa; border-color: rgba(96,165,250,.35);  background: rgba(96,165,250,.08);  }
.bd-new      { color: var(--green); border-color: rgba(34,209,122,.35); background: rgba(34,209,122,.08); }
.bd-li       { color: #60a5fa; border-color: rgba(96,165,250,.3);  background: rgba(96,165,250,.06);  }
.bd-indeed   { color: #818cf8; border-color: rgba(129,140,248,.3); background: rgba(129,140,248,.06); }
.bd-zip      { color: #38bdf8; border-color: rgba(56,189,248,.3);  background: rgba(56,189,248,.06);  }
.bd-rok      { color: #c084fc; border-color: rgba(192,132,252,.3); background: rgba(192,132,252,.06); }
.bd-other    { color: var(--text-3); border-color: var(--border-2); background: var(--surface-2); }

/* Skill chips on card */
.ck { display: flex; flex-wrap: wrap; gap: .28rem; margin-top: .55rem; }
.ck-chip {
    font-family: var(--font-mono); font-size: .68rem;
    background: var(--surface-3); color: var(--text-2);
    border: 1px solid var(--border); border-radius: 3px;
    padding: .12rem .5rem;
}

/* Salary on card */
.sal-yes {
    font-family: var(--font-mono); font-size: .78rem;
    font-weight: 600; color: var(--green);
}
.sal-no { font-family: var(--font-mono); font-size: .72rem; color: var(--text-3); }

/* Apply button */
.apply {
    display: inline-block; margin-top: .9rem;
    background: var(--accent); color: #000 !important;
    text-decoration: none !important;
    font-family: var(--font-body); font-size: .82rem; font-weight: 700;
    padding: .48rem 1.3rem; border-radius: 7px;
    letter-spacing: .3px;
    transition: background .15s, box-shadow .15s, transform .1s;
    box-shadow: 0 2px 10px rgba(232,164,39,.3);
}
.apply:hover {
    background: var(--accent-2);
    box-shadow: 0 4px 18px rgba(232,164,39,.5);
    transform: translateY(-1px);
}

/* ──────────────────── FILTER BAR ──────────────────── */
.filter-wrap {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: .8rem 1.1rem;
    margin-bottom: 1rem;
    display: flex; align-items: center; gap: .6rem; flex-wrap: wrap;
}
.filter-lbl {
    font-family: var(--font-mono); font-size: .68rem;
    color: var(--text-3); letter-spacing: 1px; text-transform: uppercase;
    white-space: nowrap;
}

/* ──────────────────── LOADING ──────────────────── */
.loading-wrap {
    text-align: center; padding: 4rem 2rem;
}
.loading-title {
    font-family: var(--font-heading); font-size: 1.8rem;
    color: var(--text); margin-bottom: .5rem;
}
.loading-sub {
    font-family: var(--font-mono); font-size: .78rem;
    color: var(--text-3); letter-spacing: .5px;
}
.dots { display: inline-flex; gap: 5px; margin-top: 1.2rem; }
.dot {
    width: 8px; height: 8px; border-radius: 50%;
    background: var(--accent);
    animation: bounce 1.4s infinite ease-in-out;
}
.dot:nth-child(2) { animation-delay: .18s; background: var(--accent-2); }
.dot:nth-child(3) { animation-delay: .36s; }
@keyframes bounce {
    0%, 80%, 100% { transform: scale(.55); opacity: .4; }
    40%            { transform: scale(1);   opacity: 1; }
}

/* Empty state */
.empty-state {
    text-align: center; padding: 4rem 2rem;
    background: var(--surface); border: 1px solid var(--border);
    border-radius: var(--card-radius);
}
.empty-icon { font-size: 2.5rem; margin-bottom: .8rem; }
.empty-title { font-family: var(--font-heading); font-size: 1.4rem; color: var(--text); }
.empty-sub { font-family: var(--font-mono); font-size: .78rem; color: var(--text-3); margin-top: .3rem; }

/* Divider */
hr { border-color: var(--border) !important; }

/* Section label */
.sec-lbl {
    font-family: var(--font-mono); font-size: .68rem;
    color: var(--text-3); letter-spacing: 1.5px; text-transform: uppercase;
    margin-bottom: .5rem; display: block;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────────────────────────────────────
DEFAULTS = {
    "step": 1,
    "resume_text": "",
    "work_pref": "Remote Only",
    "city": "",
    "min_salary": 120_000,
    "min_score": 20,
    "days_back": 3,
    "jobs": [],
    "detected_skills": [],
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ─────────────────────────────────────────────────────────────────────────────
# BACKEND HELPERS
# ─────────────────────────────────────────────────────────────────────────────
ALL_SKILLS = [
    'python', 'sql', 'r', 'scala', 'java', 'spark', 'hadoop',
    'machine learning', 'deep learning', 'nlp', 'llm', 'gpt', 'generative ai',
    'scikit-learn', 'sklearn', 'tensorflow', 'pytorch', 'keras',
    'xgboost', 'lightgbm', 'catboost', 'random forest', 'gradient boost',
    'pandas', 'numpy', 'statsmodels', 'scipy',
    'tableau', 'power bi', 'looker', 'metabase', 'superset',
    'postgresql', 'mysql', 'sql server', 'bigquery', 'snowflake', 'redshift',
    'databricks', 'dbt', 'aws', 'gcp', 'azure', 'sagemaker', 'vertex ai',
    'docker', 'kubernetes', 'git', 'airflow', 'mlflow',
    'a/b test', 'hypothesis testing', 'time series', 'forecasting',
    'etl', 'pipeline', 'feature engineering', 'logistic regression',
    'regression', 'classification', 'clustering',
    'insurance', 'fintech', 'banking', 'risk', 'actuarial',
]

METRO_MAP = {
    'washington': ['washington', 'dc', 'northern virginia', 'nova', 'maryland', 'dmv'],
    'new york':   ['new york', 'nyc', 'brooklyn', 'queens', 'new jersey', 'nj'],
    'san francisco': ['san francisco', 'sf', 'bay area', 'silicon valley', 'san jose', 'oakland'],
    'los angeles':['los angeles', 'la', 'santa monica', 'culver city', 'pasadena'],
    'chicago':    ['chicago', 'il', 'evanston', 'naperville'],
    'austin':     ['austin', 'tx'],
    'seattle':    ['seattle', 'bellevue', 'redmond', 'wa'],
    'boston':     ['boston', 'cambridge', 'ma'],
    'atlanta':    ['atlanta', 'ga'],
    'dallas':     ['dallas', 'fort worth', 'plano', 'tx'],
    'miami':      ['miami', 'fl', 'fort lauderdale'],
    'denver':     ['denver', 'boulder', 'co'],
    'phoenix':    ['phoenix', 'scottsdale', 'az'],
}

TARGET_TITLES = [
    'data scientist', 'senior data scientist', 'staff data scientist',
    'data analyst', 'senior data analyst', 'lead data analyst',
    'machine learning engineer', 'ml engineer', 'senior ml engineer',
    'applied scientist', 'quantitative analyst', 'risk analyst',
    'analytics engineer', 'business intelligence analyst',
    'bi developer', 'decision scientist', 'research scientist',
]

AVATAR_PALETTE = [
    '#b45309','#0f766e','#1d4ed8','#7c3aed','#be185d',
    '#065f46','#9a3412','#1e40af','#4c1d95','#134e4a',
]

def avatar_color(name: str) -> str:
    return AVATAR_PALETTE[abs(hash(name)) % len(AVATAR_PALETTE)]

def company_initials(name: str) -> str:
    words = (name or 'Co').strip().split()
    if len(words) == 1: return words[0][:2].upper()
    return (words[0][0] + words[-1][0]).upper()

def extract_skills(resume: str) -> list[str]:
    lower = resume.lower()
    return [s for s in ALL_SKILLS if s in lower]

def build_location_terms(work_pref: str, city: str) -> list[str]:
    base = ['remote'] if 'remote' in work_pref.lower() else []
    if city.strip():
        c = city.strip().lower()
        base.append(c)
        for metro, terms in METRO_MAP.items():
            if metro in c or c in metro:
                base.extend(terms)
    return list(dict.fromkeys(base))

def passes_location(job: dict, location_terms: list[str], work_pref: str) -> bool:
    r = job.get('is_remote')
    is_remote = r is True or str(r).lower() in ('true', '1')
    loc = ' ' + str(job.get('location', '') or '').lower() + ' '
    if 'remote' in work_pref.lower() and (is_remote or 'remote' in loc):
        return True
    if work_pref == 'Remote Only':
        return False
    return any(t in loc for t in location_terms)

def _parse_sal(text: str):
    text = text.replace(',', '')
    amounts = []
    for m in re.finditer(r'\$?\s*(\d{2,3})\s*[kK]\b', text):
        amounts.append(int(m.group(1)) * 1000)
    for m in re.finditer(r'\$\s*(\d{3})(\d{3})\b', text):
        amounts.append(int(m.group(1) + m.group(2)))
    return max((a for a in amounts if 30_000 <= a <= 600_000), default=None)

def passes_salary(job: dict, min_sal: int) -> tuple[bool, str]:
    def clean(v):
        try:   return None if v is None or (isinstance(v, float) and v != v) else int(v)
        except: return None
    lo, hi = clean(job.get('min_amount')), clean(job.get('max_amount'))
    if hi is not None:
        ok = hi >= min_sal
        return ok, (f'${lo or 0:,}–${hi:,}' if ok else '')
    if lo is not None:
        ok = lo >= int(min_sal * 0.65)
        return ok, (f'${lo:,}+' if ok else '')
    parsed = _parse_sal(str(job.get('description', '')))
    if parsed is not None:
        return parsed >= min_sal, (f'~${parsed:,}' if parsed >= min_sal else '')
    return True, ''

def score_job(job: dict, resume_skills: list[str], work_pref: str, location_terms: list[str]) -> tuple[int, list[str]]:
    title = str(job.get('title', '')).lower()
    text  = title + ' ' + str(job.get('description', '')).lower()
    score, matched = 0, []

    for t in TARGET_TITLES:
        if t in title:
            score += 40; matched.append(t.title()); break
    else:
        for w in ['data', 'scientist', 'analyst', 'machine learning', 'engineer']:
            if w in title: score += 15; break

    for sk in resume_skills:
        if sk in text: score += 4; matched.append(sk)

    r   = job.get('is_remote')
    loc = str(job.get('location', '')).lower()
    is_remote = r is True or str(r).lower() in ('true', '1') or 'remote' in loc
    if is_remote and 'remote' in work_pref.lower():
        score += 5; matched.append('Remote')
    elif any(t in loc for t in location_terms if t != 'remote'):
        score += 5
    return min(score, 100), matched[:14]

def do_scrape(queries, days_back, progress_cb):
    raw   = []
    total = len(queries) + 1
    for i, q in enumerate(queries):
        progress_cb(i / total, f'"{q}"')
        try:
            df = scrape_jobs(
                site_name=['linkedin', 'indeed', 'zip_recruiter'],
                search_term=q, location='United States',
                results_wanted=30, hours_old=days_back * 24,
                country_indeed='USA', linkedin_fetch_description=True,
            )
            if df is not None and not df.empty:
                raw.extend(df.to_dict('records'))
        except Exception:
            pass
    progress_cb((total - 1) / total, 'RemoteOK')
    cutoff = datetime.now(timezone.utc) - timedelta(days=days_back)
    for tag in ['data-science', 'machine-learning', 'data']:
        try:
            jobs = requests.get(
                f'https://remoteok.com/api?tag={tag}',
                headers={'User-Agent': 'Mozilla/5.0'}, timeout=12,
            ).json()
            for j in jobs[1:]:
                if not isinstance(j, dict): continue
                try:
                    posted = datetime.fromtimestamp(int(j.get('epoch', 0)), tz=timezone.utc)
                    if posted < cutoff: continue
                    raw.append({
                        'title':       j.get('position', ''),
                        'company':     j.get('company', ''),
                        'location':    'Remote', 'is_remote': True,
                        'job_url':     j.get('url', ''),
                        'date_posted': posted.strftime('%Y-%m-%d'),
                        'description': re.sub(r'<[^>]+>', ' ', j.get('description', '')),
                        'min_amount':  None, 'max_amount': None, 'site': 'RemoteOK',
                    })
                except Exception: continue
        except Exception: pass
    seen, out = {}, []
    for job in raw:
        k = job.get('job_url') or f"{job.get('title','')}|{job.get('company','')}"
        if k not in seen: seen[k] = True; out.append(job)
    return out

def tier(s: int) -> tuple[str, str, str]:
    if s >= 70: return '#22d17a', 'GREAT MATCH', 'great'
    if s >= 50: return '#f5a623', 'GOOD MATCH',  'good'
    return '#4a5068', 'POSSIBLE', ''

def site_bd_cls(site: str) -> str:
    return {'Linkedin':'li','Indeed':'indeed','Zip_recruiter':'zip','Remoteok':'rok'}.get(site, 'other')


# ─────────────────────────────────────────────────────────────────────────────
# NAVBAR
# ─────────────────────────────────────────────────────────────────────────────
now_str = datetime.now().strftime('%b %d, %Y')
st.markdown(f"""
<div class="nav">
    <div class="nav-wordmark">JOBMATCH</div>
    <div class="nav-dot">◈</div>
    <div class="nav-tagline">Resume-powered job intelligence</div>
    <div class="nav-right">
        <div class="nav-pill">{now_str}</div>
        <div class="nav-pill">◉ LIVE</div>
    </div>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# STEPPER
# ─────────────────────────────────────────────────────────────────────────────
STEP_LABELS = ['RESUME', 'PREFS', 'SALARY', 'RESULTS']
s = st.session_state.step

html = '<div class="stepper-wrap">'
for i, lbl in enumerate(STEP_LABELS):
    n = i + 1
    if s > n:   cc, lc, content = 'done', 'done', '✓'
    elif s == n: cc, lc, content = 'active', 'active', str(n)
    else:        cc, lc, content = '', '', str(n)
    html += f'<div class="st-node"><div class="st-circle {cc}">{content}</div><div class="st-label {lc}">{lbl}</div></div>'
    if i < len(STEP_LABELS) - 1:
        html += f'<div class="st-line {"done" if s > n else ""}"></div>'
html += '</div><div style="height:2rem"></div>'
st.markdown(html, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 1 — RESUME
# ─────────────────────────────────────────────────────────────────────────────
if s == 1:
    st.markdown('<div class="page">', unsafe_allow_html=True)
    st.markdown("""
    <div class="step-card">
        <div class="step-num">01</div>
        <div class="step-eyebrow">Step 01 of 04</div>
        <div class="step-title">Paste your résumé.</div>
        <div class="step-sub">
            We extract your skills and tailor every match to your background.
            Plain text is perfect — no formatting needed.
        </div>
    </div>
    """, unsafe_allow_html=True)

    resume = st.text_area(
        "résumé",
        value=st.session_state.resume_text,
        height=300,
        placeholder="Paste your résumé here…\n\nWe look for: Python · SQL · ML frameworks · cloud tools · domain experience",
        label_visibility="collapsed",
    )

    # Live skill detection
    if resume.strip():
        found = extract_skills(resume)
        n_words = len(resume.split())
        if found:
            chips = ''.join(f'<span class="skill-chip" style="animation-delay:{i*.05}s">{sk}</span>' for i, sk in enumerate(found[:22]))
            st.markdown(f"""
            <div class="skill-count">{len(found)} SKILLS DETECTED · {n_words} WORDS</div>
            <div class="skill-row">{chips}</div>
            <div style="height:.6rem"></div>
            """, unsafe_allow_html=True)
        else:
            st.caption("NO SKILLS DETECTED YET — paste more of your résumé")

    col1, _ = st.columns([1, 3])
    with col1:
        if st.button("Continue →", type="primary", use_container_width=True):
            if len(resume.strip()) < 50:
                st.error("Please paste at least a few lines of your résumé.")
            else:
                st.session_state.resume_text     = resume
                st.session_state.detected_skills = extract_skills(resume)
                st.session_state.step = 2
                st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 2 — PREFERENCES
# ─────────────────────────────────────────────────────────────────────────────
elif s == 2:
    st.markdown('<div class="page">', unsafe_allow_html=True)
    st.markdown("""
    <div class="step-card">
        <div class="step-num">02</div>
        <div class="step-eyebrow">Step 02 of 04</div>
        <div class="step-title">Where do you want to work?</div>
        <div class="step-sub">
            Set your work arrangement and location so we show only jobs that fit your life.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<span class="sec-lbl">Work arrangement</span>', unsafe_allow_html=True)
    work_pref = st.radio(
        "arrangement",
        ["Remote Only", "Hybrid", "On-site Only"],
        index=["Remote Only", "Hybrid", "On-site Only"].index(
            st.session_state.work_pref
            if st.session_state.work_pref in ["Remote Only", "Hybrid", "On-site Only"]
            else "Remote Only"
        ),
        format_func=lambda x: {
            "Remote Only":  "🌐  Remote Only — work from anywhere",
            "Hybrid":       "🏙️  Hybrid — mix of office & home",
            "On-site Only": "🏢  On-site — full time in office",
        }[x],
        label_visibility="collapsed",
    )

    st.markdown('<div style="height:.8rem"></div>', unsafe_allow_html=True)
    st.markdown('<span class="sec-lbl">City / metro area</span>', unsafe_allow_html=True)
    city = st.text_input(
        "city",
        value=st.session_state.city,
        placeholder="e.g. Washington DC · New York · Austin TX · San Francisco",
        disabled=(work_pref == "Remote Only"),
        label_visibility="collapsed",
    )
    if work_pref == "Remote Only":
        st.caption("NOT REQUIRED FOR REMOTE ONLY")

    st.markdown('<div style="height:.8rem"></div>', unsafe_allow_html=True)
    st.markdown('<span class="sec-lbl">Search window</span>', unsafe_allow_html=True)
    days_back = st.select_slider(
        "days",
        options=[1, 2, 3, 5, 7],
        value=st.session_state.days_back,
        format_func=lambda x: f"Last {x} day{'s' if x != 1 else ''}",
        label_visibility="collapsed",
    )

    st.markdown('<div style="height:.9rem"></div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        if st.button("← Back", use_container_width=True):
            st.session_state.step = 1; st.rerun()
    with c2:
        if st.button("Continue →", type="primary", use_container_width=True):
            if work_pref != "Remote Only" and not city.strip():
                st.error("Please enter your city for hybrid / on-site searches.")
            else:
                st.session_state.work_pref = work_pref
                st.session_state.city      = city
                st.session_state.days_back = days_back
                st.session_state.step      = 3
                st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 3 — SALARY
# ─────────────────────────────────────────────────────────────────────────────
elif s == 3:
    st.markdown('<div class="page">', unsafe_allow_html=True)
    st.markdown("""
    <div class="step-card">
        <div class="step-num">03</div>
        <div class="step-eyebrow">Step 03 of 04</div>
        <div class="step-title">What's your floor?</div>
        <div class="step-sub">
            Set your minimum salary so we cut low-paying roles before you ever see them.
            Roles without listed salaries are still shown.
        </div>
    </div>
    """, unsafe_allow_html=True)

    min_salary = st.slider(
        "sal",
        min_value=40_000, max_value=350_000, step=5_000,
        value=st.session_state.min_salary,
        format="$%d",
        label_visibility="collapsed",
    )

    tier_lbl = (
        "SENIOR / STAFF LEVEL" if min_salary >= 160_000
        else ("MID LEVEL" if min_salary >= 100_000 else "JUNIOR / ENTRY LEVEL")
    )
    st.markdown(f"""
    <div class="salary-big">
        <div class="salary-number">${min_salary:,}</div>
        <div class="salary-sub">minimum annual · USD</div>
        <span class="salary-tier">{tier_lbl}</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div style="height:.6rem"></div>', unsafe_allow_html=True)
    st.markdown('<span class="sec-lbl">Relevance sensitivity</span>', unsafe_allow_html=True)
    min_score = st.slider(
        "score",
        min_value=0, max_value=60, step=5,
        value=st.session_state.min_score,
        label_visibility="collapsed",
    )
    sens_lbl = "STRICT" if min_score >= 45 else ("BALANCED" if min_score >= 20 else "BROAD")
    st.caption(f"THRESHOLD {min_score} · {sens_lbl} — {'only close matches' if min_score >= 45 else ('balanced results' if min_score >= 20 else 'show more, filter less')}")

    st.markdown('<div style="height:.9rem"></div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        if st.button("← Back", use_container_width=True):
            st.session_state.step = 2; st.rerun()
    with c2:
        if st.button("◈  Find My Jobs", type="primary", use_container_width=True):
            st.session_state.min_salary = min_salary
            st.session_state.min_score  = min_score
            st.session_state.jobs       = []
            st.session_state.step       = 4
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 4 — RESULTS
# ─────────────────────────────────────────────────────────────────────────────
elif s == 4:

    # ── SCRAPE ───────────────────────────────────────────────────────────────
    if not st.session_state.jobs:
        st.markdown('<div class="page">', unsafe_allow_html=True)
        st.markdown("""
        <div class="loading-wrap">
            <div class="loading-title">Scanning job boards…</div>
            <div class="loading-sub">LINKEDIN · INDEED · ZIPRECRUITER · REMOTEOK</div>
            <div class="dots"><div class="dot"></div><div class="dot"></div><div class="dot"></div></div>
        </div>
        """, unsafe_allow_html=True)

        prog = st.progress(0)
        status = st.empty()

        skills        = st.session_state.detected_skills
        work_pref     = st.session_state.work_pref
        city          = st.session_state.city
        min_salary    = st.session_state.min_salary
        min_score     = st.session_state.min_score
        days_back     = st.session_state.days_back
        loc_terms     = build_location_terms(work_pref, city)

        extra = [f"data scientist {sk}" for sk in skills[:3] if sk not in ('python','sql')]
        queries = ["data scientist", "data analyst python sql", "machine learning engineer"] + extra[:2]

        def pcb(frac, msg):
            prog.progress(min(frac, .95))
            status.markdown(
                f'<div style="text-align:center;font-family:var(--font-mono);font-size:.75rem;color:var(--text-3);letter-spacing:1px">SCANNING — {msg}</div>',
                unsafe_allow_html=True,
            )

        raw = do_scrape(queries, days_back, pcb)
        prog.progress(1.0)
        status.markdown(
            f'<div style="text-align:center;font-family:var(--font-mono);font-size:.75rem;color:var(--green);letter-spacing:1px">✓ {len(raw)} LISTINGS — FILTERING</div>',
            unsafe_allow_html=True,
        )

        scored = []
        for job in raw:
            if not passes_location(job, loc_terms, work_pref): continue
            sal_ok, sal_lbl = passes_salary(job, min_salary)
            if not sal_ok: continue
            sc, kws = score_job(job, skills, work_pref, loc_terms)
            if sc < min_score: continue
            job['_score'] = sc; job['_keywords'] = kws; job['_sal_label'] = sal_lbl
            scored.append(job)

        scored.sort(key=lambda j: j['_score'], reverse=True)
        st.session_state.jobs = scored
        st.markdown('</div>', unsafe_allow_html=True)
        st.rerun()

    # ── DISPLAY RESULTS ───────────────────────────────────────────────────────
    else:
        jobs      = st.session_state.jobs
        wp        = st.session_state.work_pref
        city_lbl  = f" · {st.session_state.city}" if st.session_state.city else ""
        great     = sum(1 for j in jobs if j['_score'] >= 70)
        good      = sum(1 for j in jobs if 50 <= j['_score'] < 70)
        possible  = len(jobs) - great - good
        today     = datetime.now().strftime('%Y-%m-%d')

        st.markdown('<div class="page-wide">', unsafe_allow_html=True)

        # ── Stats banner ─────────────────────────────────────────────────────
        st.markdown(f"""
        <div class="results-band">
            <div class="results-eyebrow">◈ SCAN COMPLETE</div>
            <div class="results-title">Your Matches.</div>
            <div class="results-meta">{wp.upper()}{city_lbl.upper()} &nbsp;·&nbsp; ${st.session_state.min_salary:,}+ &nbsp;·&nbsp; LAST {st.session_state.days_back} DAY{'S' if st.session_state.days_back != 1 else ''}</div>
            <div class="stats-grid">
                <div class="stat">
                    <div class="stat-n" style="color:var(--text)">{len(jobs)}</div>
                    <div class="stat-l">Total Matches</div>
                </div>
                <div class="stat">
                    <div class="stat-n" style="color:var(--green)">{great}</div>
                    <div class="stat-l">Great (70+)</div>
                </div>
                <div class="stat">
                    <div class="stat-n" style="color:var(--amber)">{good}</div>
                    <div class="stat-l">Good (50–69)</div>
                </div>
                <div class="stat">
                    <div class="stat-n" style="color:var(--text-3)">{possible}</div>
                    <div class="stat-l">Possible</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Filter bar ────────────────────────────────────────────────────────
        fc1, fc2, fc3, fc4 = st.columns([2, 2, 1.5, 1])
        with fc1:
            f_match = st.selectbox("match", ["All matches","Great (70+)","Good (50+)"], label_visibility="collapsed")
        with fc2:
            sites = sorted({str(j.get('site', j.get('source','Board'))).capitalize() for j in jobs})
            f_site = st.selectbox("site", ["All sources"] + sites, label_visibility="collapsed")
        with fc3:
            f_loc = st.selectbox("loc", ["All","Remote only","On-site only"], label_visibility="collapsed")
        with fc4:
            if st.button("↺ Rescan", use_container_width=True):
                st.session_state.jobs = []; st.rerun()

        # Filter
        filtered = list(jobs)
        if f_match == "Great (70+)":   filtered = [j for j in filtered if j['_score'] >= 70]
        elif f_match == "Good (50+)":  filtered = [j for j in filtered if j['_score'] >= 50]
        if f_site != "All sources":
            filtered = [j for j in filtered if str(j.get('site',j.get('source','Board'))).capitalize() == f_site]
        def is_remote_job(j):
            r = j.get('is_remote')
            return r is True or str(r).lower() in ('true','1') or 'remote' in str(j.get('location','')).lower()
        if f_loc == "Remote only":    filtered = [j for j in filtered if is_remote_job(j)]
        elif f_loc == "On-site only": filtered = [j for j in filtered if not is_remote_job(j)]

        st.markdown(
            f'<div style="font-family:var(--font-mono);font-size:.68rem;color:var(--text-3);letter-spacing:1px;margin:.3rem 0 .9rem">'
            f'SHOWING {len(filtered)} OF {len(jobs)} MATCHES</div>',
            unsafe_allow_html=True,
        )

        # ── Job cards ─────────────────────────────────────────────────────────
        if not filtered:
            st.markdown("""
            <div class="empty-state">
                <div class="empty-icon">◌</div>
                <div class="empty-title">No matches for this filter.</div>
                <div class="empty-sub">TRY WIDENING YOUR CRITERIA ABOVE</div>
            </div>""", unsafe_allow_html=True)
        else:
            for idx, job in enumerate(filtered):
                sc       = job['_score']
                kws      = job.get('_keywords', [])
                sal      = job.get('_sal_label', '')
                col, lbl, tier_cls = tier(sc)
                url      = job.get('job_url') or '#'
                date     = str(job.get('date_posted', 'Recent'))
                company  = str(job.get('company', 'Company'))
                title    = str(job.get('title', 'Role'))
                location = str(job.get('location', ''))

                is_rem   = is_remote_job(job)
                loc_bd   = '<span class="bd bd-remote">🌐 REMOTE</span>' if is_rem else '<span class="bd bd-onsite">📍 ON-SITE</span>'
                new_bd   = '<span class="bd bd-new">✦ NEW</span>' if date == today else ''

                site     = str(job.get('site', job.get('source','Board'))).capitalize()
                site_bd  = f'<span class="bd bd-{site_bd_cls(site)}">{site.upper()}</span>'

                sal_html = (f'<span class="sal-yes">▲ {sal}</span>' if sal
                            else '<span class="sal-no">SALARY NOT LISTED</span>')

                chips    = ''.join(f'<span class="ck-chip">{k}</span>' for k in kws[:10])
                initials = company_initials(company)
                av_col   = avatar_color(company)

                # stagger animation
                delay = f"animation-delay:{idx * .04}s"

                st.markdown(f"""
                <div class="jcard {tier_cls}" style="{delay}">
                    <div class="jcard-inner">
                        <div class="co-sq" style="background:{av_col}">{initials}</div>
                        <div class="jcard-body">
                            <div class="jcard-title">{title}</div>
                            <div class="jcard-company">{company}</div>
                            <div class="jcard-meta">
                                <span class="meta-txt">📍 {location or 'N/A'}</span>
                                <span class="meta-txt">·</span>
                                <span class="meta-txt">{date}</span>
                                <span class="meta-txt">·</span>
                                {loc_bd} {new_bd} {site_bd}
                            </div>
                            <div style="margin-top:.4rem">{sal_html}</div>
                        </div>
                        <div class="score-col">
                            <div class="score-n" style="color:{col}">{sc}</div>
                            <div class="score-l" style="color:{col}">{lbl}</div>
                        </div>
                    </div>
                    <div class="mbar-bg">
                        <div class="mbar-fill" style="width:{sc}%;background:{col}"></div>
                    </div>
                    <div class="ck">{chips}</div>
                    <a class="apply" href="{url}" target="_blank">View &amp; Apply →</a>
                </div>
                """, unsafe_allow_html=True)

        st.markdown('<div style="height:2rem"></div>', unsafe_allow_html=True)
        st.markdown('<hr>', unsafe_allow_html=True)
        if st.button("← Start over"):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)
