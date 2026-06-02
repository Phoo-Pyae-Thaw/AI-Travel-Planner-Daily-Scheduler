import os
import re
from datetime import date, datetime, time, timedelta
from html import escape
import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"
MODEL_NAME = "Qwen/Qwen2.5-1.5B-Instruct"
BACKUP_MODEL_NAME = "google/flan-t5-base"
PAGES = [
    ("Home", "Home"),
    ("Daily Task Scheduler", "Schedule"),
    ("Travel Planner", "Travel"),
    ("History", "History"),
]
TRAVEL_INTERESTS = ["food", "shopping", "culture", "nature", "adventure", "photography", "nightlife"]

st.set_page_config(
    page_title="Productivity Planner",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=DM+Serif+Display:ital@0;1&display=swap');

:root {
    --bg: #F3FFF8;
    --primary: #7BCFB4;
    --primary-deep: #3FAF94;
    --secondary: #DFF8EC;
    --accent: #FFD6C2;
    --highlight: #DFF8EC;
    --ink: #2F3A35;
    --ink-muted: #63736B;
    --border: #D6EFE3;
    --white: #FFFFFF;
    --radius: 16px;
    --radius-lg: 24px;
    --shadow-sm: 0 8px 24px rgba(63,175,148,0.10);
    --shadow: 0 18px 42px rgba(63,175,148,0.14);
}
html, body, .stApp, [data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #F3FFF8 0%, #FFFFFF 55%, #DFF8EC 100%) !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    color: var(--ink) !important;
}
#MainMenu, footer, header { visibility: hidden; }
.block-container { max-width: 1400px; padding: 1rem 2rem 3rem !important; }
section[data-testid="stSidebar"] {
    background: rgba(255,255,255,0.97) !important;
    border-right: 1px solid var(--border) !important;
    box-shadow: 4px 0 24px rgba(63,175,148,0.08) !important;
}
section[data-testid="stSidebar"] > div { padding-top: 1.5rem !important; }
/* ── Buttons ── */
.stButton > button,
.stDownloadButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(135deg, var(--primary), var(--primary-deep)) !important;
    color: #ffffff !important;
    border: 1px solid var(--primary) !important;
    outline: none !important;
    border-radius: 12px !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.875rem !important;
    padding: 0.55rem 1.1rem !important;
    min-height: 40px !important;
    box-shadow: none !important;
    transition: none !important;
    cursor: pointer !important;
    -webkit-appearance: none !important;
    appearance: none !important;
}
.stButton > button:hover,
.stDownloadButton > button:hover,
.stFormSubmitButton > button:hover {
    background: linear-gradient(135deg, var(--primary-deep), var(--primary)) !important;
    border-color: var(--primary) !important;
    box-shadow: none !important;
    color: #ffffff !important;
}
/* Sidebar buttons get a softer look */
section[data-testid="stSidebar"] .stButton > button {
    background: rgba(243,255,248,0.94) !important;
    color: var(--ink) !important;
    border: 1px solid var(--border) !important;
    box-shadow: none !important;
    text-align: left !important;
    justify-content: flex-start !important;
    padding-left: 14px !important;
}
section[data-testid="stSidebar"] .stButton > button:hover {
    background: linear-gradient(135deg, #DFF8EC, #FFFFFF) !important;
    border-color: var(--primary) !important;
    color: var(--primary-deep) !important;
    box-shadow: none !important;
}

/* ── Inputs ── */
.stTextArea textarea {
    background: #ffffff !important;
    border: 1.5px solid var(--border) !important;
    border-radius: var(--radius) !important;
    color: var(--ink) !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 0.9rem !important;
    padding: 0.55rem 1rem !important;
    box-shadow: none !important;
    outline: none !important;
}
.stTextArea textarea:focus {
    border-color: var(--primary) !important;
    outline: none !important;
    box-shadow: 0 0 0 2px rgba(123,207,180,0.16) !important;
}
.stTextArea textarea::placeholder { color: #7E9288 !important; }
.stTextArea div,
.stTextArea [data-baseweb="base-input"],
.stTextArea [data-baseweb="textarea"] {
    background: #ffffff !important;
    border-color: var(--border) !important;
    color: var(--ink) !important;
    box-shadow: none !important;
    outline: none !important;
}
.stTextArea:focus-within div,
.stTextArea:focus-within [data-baseweb="base-input"],
.stTextArea:focus-within [data-baseweb="textarea"] {
    border-color: var(--primary) !important;
    box-shadow: 0 0 0 2px rgba(123,207,180,0.16) !important;
}

/* ── Labels ── */
.stTextInput label, .stTextArea label, .stSelectbox label,
.stDateInput label, .stTimeInput label, .stNumberInput label,
.stSlider label, .stFileUploader label, .stMultiSelect label,
.stRadio label, .stRadio > label {
    color: var(--ink) !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
}
.stRadio label p,
.stRadio label span,
.stRadio [data-testid="stMarkdownContainer"] p {
    color: var(--ink) !important;
    font-weight: 700 !important;
}
.stRadio input[type="radio"] {
    accent-color: var(--primary) !important;
}

/* ── Streamlit inputs: one border only on the outer control ── */
div[data-baseweb="input"],
div[data-baseweb="select"] > div,
.stMultiSelect div[data-baseweb="select"] > div {
    background: #ffffff !important;
    border: 1.5px solid var(--border) !important;
    border-radius: var(--radius) !important;
    box-shadow: none !important;
    overflow: hidden !important;
    outline: none !important;
}
.stNumberInput button,
.stNumberInput [data-testid="stNumberInputStepUp"],
.stNumberInput [data-testid="stNumberInputStepDown"] {
    background: linear-gradient(135deg, var(--primary), var(--primary-deep)) !important;
    color: #ffffff !important;
    border: 1px solid var(--primary) !important;
    box-shadow: none !important;
}
.stNumberInput input {
    background: #ffffff !important;
    color: var(--ink) !important;
}
div[data-baseweb="input"] > div,
div[data-baseweb="base-input"],
div[data-baseweb="select"] > div > div {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    outline: none !important;
}
div[data-baseweb="input"] input,
div[data-baseweb="select"] input,
div[data-baseweb="select"] div,
.stMultiSelect div[data-baseweb="select"] div {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    color: var(--ink) !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    outline: none !important;
}
.stMultiSelect [data-baseweb="tag"],
.stMultiSelect [data-baseweb="tag"] span,
.stMultiSelect button[aria-label*="close by backspace"] {
    background: var(--primary) !important;
    color: #ffffff !important;
    border-color: var(--primary) !important;
    box-shadow: none !important;
}
.stMultiSelect [data-baseweb="tag"] svg,
.stMultiSelect button[aria-label*="close by backspace"] svg {
    fill: #ffffff !important;
    color: #ffffff !important;
}
div[data-baseweb="input"] input::placeholder {
    color: #7E9288 !important;
}
div[data-baseweb="input"]:focus-within,
div[data-baseweb="select"] > div:focus-within {
    border-color: var(--primary) !important;
    box-shadow: 0 0 0 2px rgba(123,207,180,0.16) !important;
}
/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(243,255,248,0.95) !important;
    border: 1px solid var(--border) !important;
    border-radius: 999px !important;
    padding: 4px !important;
    gap: 2px !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 999px !important;
    color: var(--ink-muted) !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 600 !important;
    padding: 8px 20px !important;
    border: none !important;
    background: transparent !important;
}
.stTabs [aria-selected="true"] {
    background: #ffffff !important;
    color: var(--primary-deep) !important;
    box-shadow: 0 2px 8px rgba(63,175,148,0.14) !important;
}
/* ── Progress bar ── */
.stProgress > div > div > div {
    background: linear-gradient(90deg, var(--primary), var(--secondary)) !important;
    border-radius: 999px !important;
}
/* ── Expander ── */
.streamlit-expanderHeader {
    background: #ffffff !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    color: var(--ink) !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 600 !important;
}
/* ── Custom components ── */
.hero {
    background: linear-gradient(135deg, #ffffff 0%, #F3FFF8 55%, #DFF8EC 100%);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    box-shadow: var(--shadow);
    padding: 28px 32px;
    margin-bottom: 24px;
    overflow: hidden;
}
.hero-kicker {
    color: var(--primary-deep);
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    margin-bottom: 8px;
}
.hero-title {
    font-family: 'DM Serif Display', serif;
    font-size: 2.1rem;
    color: var(--ink);
    line-height: 1.1;
    margin-bottom: 8px;
}
.hero-sub {
    color: var(--ink-muted);
    font-size: 0.95rem;
    max-width: 700px;
    line-height: 1.6;
}
.metric-card {
    background: #ffffff;
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    box-shadow: var(--shadow-sm);
    padding: 20px;
    height: 100%;
}
.metric-label {
    color: var(--ink-muted);
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin-bottom: 8px;
}
.metric-value {
    font-family: 'DM Serif Display', serif;
    font-size: 2.4rem;
    color: var(--primary-deep);
    line-height: 1;
    margin-bottom: 4px;
}
.metric-note { color: var(--ink-muted); font-size: 0.82rem; }

.card {
    background: linear-gradient(135deg, #ffffff, #F3FFF8);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    box-shadow: var(--shadow-sm);
    padding: 20px;
    margin-bottom: 14px;
}
.home-card {
    min-height: 138px;
    position: relative;
}
.home-card::after {
    content: "→";
    color: var(--primary-deep);
    font-size: 1.4rem;
    font-weight: 800;
    position: absolute;
    right: 20px;
    bottom: 16px;
}
.home-banner {
    background: linear-gradient(135deg, #FFD6C2, #ffffff);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    box-shadow: var(--shadow-sm);
    margin-top: 22px;
    padding: 22px;
}
.home-banner-title {
    color: var(--primary-deep);
    font-family: 'DM Serif Display', serif;
    font-size: 1.45rem;
    margin-bottom: 6px;
}
.home-banner-text {
    color: var(--ink-muted);
    line-height: 1.65;
}
.mini-card {
    background: #ffffff;
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 14px;
    margin-bottom: 10px;
    transition: all 0.2s;
}
.mini-card:hover { border-color: var(--primary); box-shadow: var(--shadow-sm); transform: translateY(-1px); }
.output-card {
    background: #ffffff;
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 20px;
    max-height: 500px;
    overflow-y: auto;
    white-space: pre-wrap;
    line-height: 1.8;
    color: var(--ink);
    font-size: 0.9rem;
    margin: 12px 0;
    box-shadow: var(--shadow-sm);
}
.empty-state {
    background: rgba(223,248,236,0.55);
    border: 1.5px dashed var(--border);
    border-radius: var(--radius-lg);
    color: var(--ink-muted);
    padding: 32px 20px;
    text-align: center;
    font-size: 0.9rem;
}
.badge {
    border-radius: 999px;
    display: inline-block;
    font-size: 0.72rem;
    font-weight: 700;
    padding: 3px 10px;
}
.b-rose { background: #DFF8EC; color: #257B68; }
.b-amber { background: #FFE8DB; color: #8A563F; }
.b-green { background: #DFF8EC; color: #257B68; }
.b-purple { background: #EAF7F1; color: #3F7B69; }
.b-red { background: #FFE1D6; color: #8A4A36; }
.b-gray { background: #EEF7F1; color: #5D6D65; }

.section-title {
    color: var(--primary-deep);
    font-size: 0.75rem;
    font-weight: 800;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin: 20px 0 10px;
}
.progress-shell { background: #DFF8EC; border-radius: 999px; height: 10px; overflow: hidden; margin: 8px 0; }
.progress-fill { background: linear-gradient(90deg, var(--primary), var(--accent)); border-radius: 999px; height: 10px; }

.circle-wrap {
    display: flex; align-items: center; justify-content: center;
    background: conic-gradient(var(--primary) calc(var(--p) * 1%), #DFF8EC 0);
    border-radius: 50%;
    width: 120px; height: 120px;
    margin: 0 auto 12px;
}
.circle-inner {
    background: white;
    border-radius: 50%;
    width: 86px; height: 86px;
    display: flex; align-items: center; justify-content: center;
    font-family: 'DM Serif Display', serif;
    font-size: 1.4rem;
    color: var(--primary-deep);
}
.timeline { border-left: 2px solid var(--border); margin-left: 10px; padding-left: 20px; }
.timeline-item { margin-bottom: 16px; }
.timeline-dot {
    width: 10px; height: 10px;
    background: var(--primary);
    border-radius: 50%;
    display: inline-block;
    margin-right: 10px;
    vertical-align: middle;
}
.brand-box {
    background: linear-gradient(135deg, #F3FFF8, #ffffff);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 18px;
    margin-bottom: 16px;
    box-shadow: var(--shadow-sm);
}
.brand-name {
    font-family: 'DM Serif Display', serif;
    color: var(--primary-deep);
    font-size: 1.2rem;
    margin-bottom: 4px;
}
.brand-sub { color: var(--ink-muted); font-size: 0.78rem; }

.nav-pill {
    background: linear-gradient(135deg, #DFF8EC, #F3FFF8);
    border-radius: 999px;
    color: var(--primary-deep);
    display: inline-block;
    font-size: 0.73rem;
    font-weight: 700;
    padding: 4px 12px;
    margin: 4px 0 10px;
}
@media (max-width: 768px) {
    .hero-title { font-size: 1.6rem; }
    .block-container { padding: 0.75rem 1rem 2rem !important; }
}
</style>
""", unsafe_allow_html=True)
# State init
def init_state():
    defaults = {
        "page": "Home",
        "sidebar_visible": True,
        "saved_plans": [],
        "daily_schedule": "",
        "daily_inputs": {},
        "travel_plan": "",
        "travel_inputs": {},
        "activity": [],
        "model_choice": MODEL_NAME,
        "last_error": "",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()
if st.session_state.page not in [p for p, _ in PAGES]:
    st.session_state.page = "Home"

# Model helpers
@st.cache_resource(show_spinner=False)
def load_local_generator(model_name=MODEL_NAME):
    from transformers import pipeline

    try:
        return pipeline("text-generation", model=model_name, tokenizer=model_name), model_name
    except Exception:
        try:
            return pipeline("text2text-generation", model=BACKUP_MODEL_NAME, tokenizer=BACKUP_MODEL_NAME), BACKUP_MODEL_NAME
        except Exception as exc:
            return None, str(exc)

def fallback_plan(prompt, plan_kind="daily"):
    if plan_kind == "travel":
        return (
            "Day 1: Arrival and city exploring\n\n"
            "Morning:\n"
            "Arrive, check in, and rest.\n\n"
            "Afternoon:\n"
            "Visit nearby attractions and take photos.\n\n"
            "Evening:\n"
            "Try a local restaurant and walk around the city center.\n\n"
            "Food suggestion:\n"
            "Try a popular local dish or cafe near your hotel.\n\n"
            "Budget note:\n"
            "Keep transport and food costs within your daily budget.\n\n"
            "Day 2: Main sights\n\n"
            "Morning:\n"
            "Visit one main landmark early before it gets busy.\n\n"
            "Afternoon:\n"
            "Explore a nearby museum, market, or park.\n\n"
            "Evening:\n"
            "Have dinner near your stay and rest.\n\n"
            "Food suggestion:\n"
            "Choose a simple local meal close to your route.\n\n"
            "Budget note:\n"
            "Save extra money for tickets, snacks, and transport."
        )
    return (
        "Morning\n"
        "8:00 AM - 9:00 AM\n"
        "Breakfast and prepare for the day\n\n"
        "9:00 AM - 10:30 AM\n"
        "Work on assignment\n\n"
        "Afternoon\n"
        "12:00 PM - 1:00 PM\n"
        "Lunch break\n\n"
        "1:00 PM - 3:00 PM\n"
        "Study or complete important tasks\n\n"
        "Evening\n"
        "6:00 PM - 7:00 PM\n"
        "Dinner and rest"
    )

def generate_ai_response(prompt, max_length=512, plan_kind="daily"):
    try:
        generator, loaded_model = load_local_generator(st.session_state.get("model_choice", MODEL_NAME))
        if generator is None:
            st.session_state.last_error = (
                "The model could not load locally. Showing a simple backup plan."
            )
            return fallback_plan(prompt, plan_kind)
        is_text_generation = loaded_model.startswith("Qwen/")
        kwargs = {"max_new_tokens": max_length, "do_sample": False, "truncation": True}
        if is_text_generation:
            kwargs["return_full_text"] = False
        output = generator(prompt, **kwargs)
        text = output[0].get("generated_text", "").strip()
        return text or fallback_plan(prompt, plan_kind)
    except Exception as exc:
        st.session_state.last_error = "Plan generation failed safely: " + str(exc)[:180]
        return fallback_plan(prompt, plan_kind)

def api_post(endpoint, payload, timeout=None):
    timeout = float(os.getenv("PRODUCTIVITY_API_TIMEOUT", "4")) if timeout is None else timeout
    try:
        r = requests.post(f"{API_URL}{endpoint}", json=payload, timeout=(2, timeout))
        return r.json(), r.status_code
    except requests.RequestException:
        return {"detail": "Backend unavailable"}, 503

def ai_generate(endpoint, payload, fallback_prompt, response_key="plan", plan_kind="daily", fallback_text=""):
    try:
        data, status = api_post(endpoint, payload)
        if status == 200:
            result = data.get(response_key) or data.get("result") or ""
            if result:
                return result
    except Exception:
        pass
    if os.getenv("PRODUCTIVITY_USE_LOCAL_MODEL", "0") != "1":
        st.session_state.last_error = (
            ""
        )
        return fallback_text or fallback_plan(fallback_prompt, plan_kind)
    return generate_ai_response(fallback_prompt, plan_kind=plan_kind)

# Navigation
def go_to_page(name):
    if st.session_state.page != name:
        st.session_state.previous_page = st.session_state.page
        st.session_state.page = name

#  Utilities 
def add_activity(text):
    st.session_state.activity.insert(0, f"{datetime.now().strftime('%H:%M')} - {text}")
    st.session_state.activity = st.session_state.activity[:10]

def save_plan(title, plan_type, text):
    if not text:
        return
    item = {
        "title": title or f"{plan_type} plan {date.today().isoformat()}",
        "type": plan_type,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "plan": text,
    }
    st.session_state.saved_plans.insert(0, item)
    add_activity(f"Saved plan: {item['title']}")

def history_title(plan_type, inputs):
    if plan_type == "Daily":
        return "Daily schedule " + inputs.get("date", date.today().isoformat())
    return "Trip to " + (inputs.get("destination") or "destination")

def hero(kicker, title, subtitle):
    st.markdown(
        '<div class="hero">'
        '<div class="hero-kicker">' + escape(kicker) + '</div>'
        '<div class="hero-title">' + escape(title) + '</div>'
        '<div class="hero-sub">' + escape(subtitle) + '</div>'
        '</div>',
        unsafe_allow_html=True,
    )

def section(title):
    st.markdown('<div class="section-title">' + escape(title) + '</div>', unsafe_allow_html=True)

def output_card(text):
    st.markdown('<div class="output-card">' + escape(text) + '</div>', unsafe_allow_html=True)

def render_side_navigation():
    icons = {
        "Home": "⌂",
        "Daily Task Scheduler": "✓",
        "Travel Planner": "✈",
        "History": "◷",
    }

    if st.session_state.sidebar_visible:
        st.markdown(
            '<div class="brand-box"><div class="brand-name">Productivity Planner</div>'
            '<div class="brand-sub">Soft mint daily and travel planning</div></div>',
            unsafe_allow_html=True,
        )
        if st.button("Hide sidebar", key="inline_hide_sidebar", use_container_width=True):
            st.session_state.sidebar_visible = False
            st.rerun()
    else:
        if st.button("Show sidebar", key="inline_show_sidebar", use_container_width=True):
            st.session_state.sidebar_visible = True
            st.rerun()

    st.markdown('<div class="nav-pill">Side navigation</div>', unsafe_allow_html=True)
    for page_name, _ in PAGES:
        label = (icons.get(page_name, "•") + " ") + page_name
        if st.session_state.page == page_name:
            label = "● " + label
        if st.button(label, key="inline_side_nav_" + page_name, use_container_width=True):
            go_to_page(page_name)
            st.rerun()

    if st.session_state.sidebar_visible:
        st.markdown('<div class="section-title">Saved</div>', unsafe_allow_html=True)
        st.write(str(len(st.session_state.saved_plans)) + " saved plans")

# PAGES
def plan_card(title, body, badge="Plan"):
    st.markdown(
        '<div class="card home-card"><div class="badge b-rose">' + escape(badge) + '</div><br>'
        '<b style="color:var(--primary-deep);font-size:1.15rem">' + escape(title) + '</b><br>'
        '<span style="color:var(--ink-muted)">' + escape(body) + '</span></div>',
        unsafe_allow_html=True,
    )

def dashboard_page():
    hero("Welcome", "Productivity Planner",
         "Create simple daily schedules and travel plans in one calm workspace.")

    c1, c2 = st.columns(2)
    c1.markdown(
        '<div class="card"><div class="section-title" style="margin-top:0">What do you want to plan today?</div>'
        '<div style="font-size:1.35rem;font-weight:800;color:var(--ink)">Choose your next planning flow.</div>'
        '<p style="color:var(--ink-muted);line-height:1.6">Build a focused day or map out a trip, then save the result for later.</p></div>',
        unsafe_allow_html=True,
    )
    c2.markdown(
        '<div class="card"><div class="section-title" style="margin-top:0">Motivational quote</div>'
        '<div style="font-family:DM Serif Display,serif;font-size:1.6rem;color:var(--primary-deep)">Small plans make big days feel possible.</div></div>',
        unsafe_allow_html=True,
    )
    a1, a2 = st.columns(2)
    with a1:
        plan_card("Make a Daily Schedule", "Turn your tasks and available time into a clear plan.", "Daily")
        if st.button("Open Daily Task Scheduler", use_container_width=True):
            go_to_page("Daily Task Scheduler")
            st.rerun()
    with a2:
        plan_card("Make a Travel Plan", "Create a useful day-by-day itinerary and budget notes.", "Travel")
        if st.button("Open Travel Planner", use_container_width=True):
            go_to_page("Travel Planner")
            st.rerun()

    section("Recent plans")
    if st.session_state.saved_plans:
        for item in st.session_state.saved_plans[:4]:
            st.markdown(
                '<div class="mini-card"><b>' + escape(item["title"]) + '</b> '
                '<span class="badge b-green">' + escape(item["type"]) + '</span><br>'
                '<span style="color:var(--ink-muted)">' + escape(item["created_at"]) + '</span></div>',
                unsafe_allow_html=True,
            )
    else:
        st.markdown('<div class="empty-state">Generated and saved plans will show up here.</div>', unsafe_allow_html=True)

def render_history_column(title, items):
    section(title)
    if not items:
        st.markdown('<div class="empty-state">No plans generated yet.</div>', unsafe_allow_html=True)
        return

    for item in items:
        with st.expander(item["title"] + " · " + item["created_at"]):
            st.markdown(
                '<span class="badge b-green">' + escape(item["type"]) + '</span> '
                '<span style="color:var(--ink-muted);font-size:0.85rem">'
                + escape(item["created_at"]) + '</span>',
                unsafe_allow_html=True,
            )
            output_card(item["plan"])

def history_page():
    hero("History", "Generated Plan History",
         "Review every daily schedule and travel itinerary you generated in this session.")

    daily_plans = [item for item in st.session_state.saved_plans if item.get("type") == "Daily"]
    travel_plans = [item for item in st.session_state.saved_plans if item.get("type") == "Travel"]

    c1, c2 = st.columns(2, gap="large")
    with c1:
        render_history_column("Daily Plans", daily_plans)
    with c2:
        render_history_column("Travel Plans", travel_plans)

def build_daily_prompt(inputs):
    return f"""
Create a short beginner-friendly daily task schedule.
Date: {inputs['date']}
Wake-up time: {inputs['wake_time']}
Sleep time: {inputs['sleep_time']}
Tasks: {inputs['tasks']}
Schedule style: {inputs['schedule_style']}

Rules:
- Keep it short, clear, simple, and realistic.
- Use the user's tasks.
- Do not write long paragraphs.
- Do not repeat sentences.
- Do not add priority labels.
- Do not add an advice section.
- Group the schedule into Morning, Afternoon, and Evening.
- Use this exact style:
Morning
8:00 AM - 9:00 AM
Breakfast and prepare for the day

Afternoon
12:00 PM - 1:00 PM
Lunch break
"""

def format_clock(value):
    return value.strftime("%I:%M %p").lstrip("0")


def format_time_range(start, end):
    return format_clock(start) + " - " + format_clock(end)


def simple_daily_blocks(inputs):
    tasks = [task.strip() for task in inputs.get("tasks", "").splitlines() if task.strip()]
    if not tasks:
        tasks = ["Work on assignment", "Study or complete important tasks", "Dinner and rest"]

    start = datetime.strptime(inputs.get("wake_time", "07:30:00"), "%H:%M:%S")
    end = datetime.strptime(inputs.get("sleep_time", "22:30:00"), "%H:%M:%S")
    if end <= start:
        end = end.replace(day=end.day + 1)

    available_minutes = max(30, int((end - start).total_seconds() // 60))
    style = inputs.get("schedule_style", "Balanced")
    break_minutes = {"Relaxed": 15, "Balanced": 10, "Productive": 5}.get(style, 10)
    if (len(tasks) * 10) + (break_minutes * max(0, len(tasks) - 1)) > available_minutes:
        break_minutes = 0
    work_minutes = max(5, (available_minutes - break_minutes * max(0, len(tasks) - 1)) // len(tasks))

    grouped = {"Morning": [], "Afternoon": [], "Evening": []}
    current = start
    for index, task in enumerate(tasks):
        block_end = current + timedelta(minutes=work_minutes)
        if index == len(tasks) - 1 or block_end > end:
            block_end = min(block_end, end)
        label_hour = current.hour
        section_name = "Morning" if label_hour < 12 else "Afternoon" if label_hour < 17 else "Evening"
        grouped[section_name].append((format_time_range(current, block_end), task))
        current = block_end + timedelta(minutes=break_minutes)
        if current >= end and index < len(tasks) - 1:
            current = end - timedelta(minutes=max(5, len(tasks) - index - 1))

    return [(name, blocks) for name, blocks in grouped.items() if blocks]

def simple_daily_plan(inputs):
    lines = []
    for section_name, blocks in simple_daily_blocks(inputs):
        lines.append(section_name)
        for time_range, activity in blocks:
            lines.append(time_range)
            lines.append(activity)
            lines.append("")
    return "\n".join(lines).strip()

def render_daily_schedule_cards(inputs):
    for section_name, blocks in simple_daily_blocks(inputs):
        st.markdown('<div class="section-title">' + escape(section_name) + '</div>', unsafe_allow_html=True)
        for time_range, activity in blocks:
            st.markdown(
                '<div class="mini-card">'
                '<b style="color:var(--primary-deep);font-size:1rem">' + escape(time_range) + '</b><br>'
                '<span style="color:var(--ink);font-size:0.98rem">' + escape(activity) + '</span>'
                '</div>',
                unsafe_allow_html=True,
            )
def generate_daily(inputs):
    prompt = build_daily_prompt(inputs)
    return ai_generate(
        "/generate-plan",
        {
            "plan_type": "Daily",
            "goal": inputs["tasks"] or "Plan a productive day",
            "available_time": inputs["wake_time"] + " to " + inputs["sleep_time"],
            "deadline": inputs["date"],
            "priority": inputs["schedule_style"],
            "preferences": "Schedule style: " + inputs["schedule_style"],
            "source_text": inputs["tasks"],
        },
        prompt,
        plan_kind="daily",
        fallback_text=simple_daily_plan(inputs),
    )
def daily_schedule_page():
    hero("Daily Task Scheduler", "Plan Your Day",
         "Make a short schedule with clear time blocks.")

    with st.form("daily_planner_form"):
        c1, c2, c3 = st.columns(3)
        schedule_date = c1.date_input("Date", value=date.today())
        wake_time = c2.time_input("Wake-up time", value=time(7, 30))
        sleep_time = c3.time_input("Sleep time", value=time(22, 30))
        task_text = st.text_area("Task list", placeholder="Write report\nStudy chapter 4\nWorkout\nCall dentist", height=120)
        schedule_style = st.radio("Schedule style", ["Relaxed", "Balanced", "Productive"], horizontal=True, index=1)
        submitted = st.form_submit_button("Generate Schedule", use_container_width=True)

    if submitted:
        inputs = {
            "date": str(schedule_date),
            "wake_time": str(wake_time),
            "sleep_time": str(sleep_time),
            "tasks": task_text,
            "schedule_style": schedule_style,
        }
        st.session_state.daily_inputs = inputs
        with st.spinner("Generating your schedule..."):
            st.session_state.daily_schedule = generate_daily(inputs)
        save_plan(history_title("Daily", inputs), "Daily", st.session_state.daily_schedule)
        add_activity("Generated daily schedule")

    if st.session_state.daily_schedule:
        section("Schedule")
        render_daily_schedule_cards(st.session_state.daily_inputs)
        cc1, cc2 = st.columns(2)
        if cc1.button("Regenerate Schedule", use_container_width=True):
            with st.spinner("Regenerating schedule..."):
                st.session_state.daily_schedule = generate_daily(st.session_state.daily_inputs)
            save_plan(history_title("Daily", st.session_state.daily_inputs), "Daily", st.session_state.daily_schedule)
            st.rerun()
        if cc2.button("Save Schedule", use_container_width=True):
            save_plan(history_title("Daily", st.session_state.daily_inputs), "Daily", st.session_state.daily_schedule)
            st.success("Schedule saved.")

def build_travel_prompt(inputs):
    return f"""
Create a short beginner-friendly travel itinerary.
Destination: {inputs['destination']}
Travel dates: {inputs['dates']}
Number of travelers: {inputs['travelers']}
Budget: {inputs['budget']}
Travel style: {inputs['style']}
Interests: {', '.join(inputs['interests'])}
Accommodation notes: {inputs['accommodation']}
Transportation preference: {inputs['transport']}
Special requirements: {inputs['requirements']}

Rules:
- Keep it short, clear, simple, and realistic.
- Do not write long paragraphs.
- Do not repeat sentences.
- Each day must include Morning, Afternoon, Evening, Places to visit, and Food suggestion.
- Add separate Budget breakdown and Packing checklist sections.
- Do not include a map section.
- Do not add a separate advice section.
- Use this exact style:
Day 1: Arrival and city exploring

Morning:
One simple activity.

Afternoon:
One simple activity.

Evening:
One simple activity.

Food suggestion:
One simple food idea.
"""

def trip_length_from_dates(text):
    text = (text or "").strip()
    if not text:
        return 3
    lowered = text.lower()
    number_words = {
        "one": 1,
        "two": 2,
        "three": 3,
        "four": 4,
        "five": 5,
        "six": 6,
        "seven": 7,
        "eight": 8,
        "nine": 9,
        "ten": 10,
        "eleven": 11,
        "twelve": 12,
        "thirteen": 13,
        "fourteen": 14,
        "fifteen": 15,
        "sixteen": 16,
        "seventeen": 17,
        "eighteen": 18,
        "nineteen": 19,
        "twenty": 20,
    }
    word_match = re.search(
        r"\b(" + "|".join(number_words.keys()) + r")\s*(day|days|d)\b",
        lowered,
    )
    if word_match:
        return max(1, min(30, number_words[word_match.group(1)]))
    day_match = re.search(r"(\d+)\s*(day|days|d)\b", lowered)
    if day_match:
        return max(1, min(30, int(day_match.group(1))))
    range_match = re.search(r"\b(\d{1,2})\s*(?:-|–|to)\s*(\d{1,2})\b", lowered)
    if range_match:
        start_day = int(range_match.group(1))
        end_day = int(range_match.group(2))
        if end_day >= start_day:
            return max(1, min(30, end_day - start_day + 1))
    numbers = re.findall(r"\d+", lowered)
    if len(numbers) == 1:
        return max(1, min(30, int(numbers[0])))
    return 3

def simple_travel_days(inputs):
    destination = inputs.get("destination") or "the city"
    interest_text = ", ".join(inputs.get("interests", [])) or "local places"
    day_count = trip_length_from_dates(inputs.get("dates", ""))
    themes = [
        ("Arrival and city exploring", "Arrive, check in, and rest.", f"Visit nearby attractions in {destination} and take photos.", "Try a local restaurant and walk around the city center."),
        ("Main sights", "Visit a main attraction early before it gets busy.", f"Explore a place connected to your interests: {interest_text}.", "Have dinner nearby and return to your stay without rushing."),
        ("Culture and local neighborhoods", "Visit a museum, temple, gallery, or historic area.", "Walk through a local neighborhood and stop at small shops.", "Try a relaxed dinner close to your route."),
        ("Nature or scenic day", "Visit a park, viewpoint, garden, beach, or nature area.", "Take photos and keep the afternoon easy.", "Eat near your accommodation and rest."),
        ("Food and shopping", "Start with a market, cafe, or breakfast spot.", "Shop for small souvenirs and visit one nearby attraction.", "Try a popular local dinner place."),
        ("Flexible exploring", "Choose one place you missed earlier.", "Keep time open for rest, shopping, or photos.", "Pack a little and enjoy a simple dinner."),
    ]
    days = []
    for index in range(day_count):
        theme, morning, afternoon, evening = themes[index % len(themes)]
        if index == day_count - 1 and day_count > 1:
            theme = "Final day and easy departure"
            morning = "Pack your bags and check your travel documents."
            afternoon = "Visit one nearby place if you have time."
            evening = "Leave for the airport, station, or next destination."
        days.append(
            {
                "title": f"Day {index + 1}: {theme}",
                "morning": morning,
                "afternoon": afternoon,
                "evening": evening,
                "places": "Choose places close to each other to save time.",
                "food": "Try a local dish, cafe, or restaurant near your planned area.",
            }
        )
    return days

def simple_travel_plan(inputs):
    lines = []
    for day in simple_travel_days(inputs):
        lines.extend([
            day["title"],
            "",
            "Morning:",
            day["morning"],
            "",
            "Afternoon:",
            day["afternoon"],
            "",
            "Evening:",
            day["evening"],
            "",
            "Places to visit:",
            day["places"],
            "",
            "Food suggestion:",
            day["food"],
            "",
        ])
    lines.extend([
        "Budget breakdown",
        "Accommodation: keep this as your biggest cost.",
        "Food: plan a daily meal budget.",
        "Transport: keep extra money for rides or tickets.",
        "Activities: save some money for entrance fees.",
        "",
        "Packing checklist",
        "Travel documents",
        "Phone charger and adapter",
        "Comfortable shoes",
        "Daily medicine and toiletries",
        "Weather-appropriate clothes",
    ])
    return "\n".join(lines).strip()

def render_travel_plan_cards(inputs):
    for day in simple_travel_days(inputs):
        st.markdown(
            '<div class="card">'
            '<div class="section-title" style="margin-top:0">' + escape(day["title"]) + '</div>'
            '<div class="mini-card"><b>Morning</b><br>' + escape(day["morning"]) + '</div>'
            '<div class="mini-card"><b>Afternoon</b><br>' + escape(day["afternoon"]) + '</div>'
            '<div class="mini-card"><b>Evening</b><br>' + escape(day["evening"]) + '</div>'
            '<div class="mini-card"><b>Places to visit</b><br>' + escape(day["places"]) + '</div>'
            '<div class="mini-card"><b>Food suggestion</b><br>' + escape(day["food"]) + '</div>'
            '</div>',
            unsafe_allow_html=True,
        )
    st.markdown(
        '<div class="card">'
        '<div class="section-title" style="margin-top:0">Budget breakdown</div>'
        '<div class="mini-card"><b>Accommodation</b><br>Keep this as your biggest cost.</div>'
        '<div class="mini-card"><b>Food</b><br>Plan a daily meal budget.</div>'
        '<div class="mini-card"><b>Transport</b><br>Keep extra money for rides or tickets.</div>'
        '<div class="mini-card"><b>Activities</b><br>Save some money for entrance fees.</div>'
        '</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="card">'
        '<div class="section-title" style="margin-top:0">Packing checklist</div>'
        '<div class="mini-card">Travel documents</div>'
        '<div class="mini-card">Phone charger and adapter</div>'
        '<div class="mini-card">Comfortable shoes</div>'
        '<div class="mini-card">Daily medicine and toiletries</div>'
        '<div class="mini-card">Weather-appropriate clothes</div>'
        '</div>',
        unsafe_allow_html=True,
    )

def generate_travel(inputs):
    prompt = build_travel_prompt(inputs)
    return ai_generate(
        "/travel-plan",
        {
            "destination": inputs["destination"],
            "dates": inputs["dates"],
            "budget": inputs["budget"],
            "interests": ", ".join(inputs["interests"]) + ". Style: " + inputs["style"] + ". Transport: " + inputs["transport"] + ". Requirements: " + inputs["requirements"],
            "travelers": inputs["travelers"],
            "style": inputs["style"],
            "accommodation": inputs["accommodation"],
            "transportation": inputs["transport"],
            "requirements": inputs["requirements"],
        },
        prompt,
        plan_kind="travel",
        fallback_text=simple_travel_plan(inputs),
    )

def travel_page():
    hero("Travel Planner", "Plan a Simple Trip",
         "Make a useful day-by-day itinerary with food suggestions and budget notes.")

    with st.form("travel_form"):
        c1, c2 = st.columns(2)
        destination = c1.text_input("Destination", placeholder="Tokyo, Japan")
        dates = c2.text_input("Travel dates", placeholder="June 10-15, 2026")
        c3, c4, c5 = st.columns(3)
        travelers = c3.number_input("Number of travelers", min_value=1, max_value=20, value=2)
        budget = c4.text_input("Budget", placeholder="$1,500 USD")
        style = c5.radio("Travel style", ["Relaxed", "Balanced", "Packed"], horizontal=True, index=1)
        interests = st.multiselect("Interests", TRAVEL_INTERESTS, default=["food", "culture", "photography"])
        c6, c7 = st.columns(2)
        accommodation = c6.text_area("Accommodation notes", placeholder="Near transit, quiet hotel, family room...", height=90)
        transport = c7.selectbox("Transportation preference", ["Public transit", "Walking", "Rental car", "Rideshare", "Mixed"])
        requirements = st.text_area("Special requirements", placeholder="Dietary needs, accessibility, visa reminders, kid-friendly pacing...", height=90)
        submit = st.form_submit_button("Generate Travel Plan", use_container_width=True)

    if submit:
        inputs = {
            "destination": destination,
            "dates": dates or "Flexible",
            "travelers": str(travelers),
            "budget": budget or "Not specified",
            "style": style,
            "interests": interests,
            "accommodation": accommodation,
            "transport": transport,
            "requirements": requirements,
        }
        st.session_state.travel_inputs = inputs
        with st.spinner("Generating your travel itinerary..."):
            st.session_state.travel_plan = generate_travel(inputs)
        save_plan(history_title("Travel", inputs), "Travel", st.session_state.travel_plan)
        add_activity("Generated travel plan: " + (destination or "trip"))

    if st.session_state.travel_plan:
        inputs = st.session_state.travel_inputs
        st.markdown(
            '<div class="hero"><div class="hero-kicker">Destination</div><div class="hero-title">'
            + escape(inputs.get("destination") or "Your trip") + '</div><div class="hero-sub">'
            + escape(inputs.get("dates", "Flexible dates")) + ' · ' + escape(inputs.get("budget", "Budget flexible")) + '</div></div>',
            unsafe_allow_html=True,
        )
        s1, s2, s3 = st.columns(3)
        s1.markdown('<div class="metric-card"><div class="metric-label">Travelers</div><div class="metric-value">' + escape(inputs.get("travelers", "1")) + '</div><div class="metric-note">People included</div></div>', unsafe_allow_html=True)
        s2.markdown('<div class="metric-card"><div class="metric-label">Style</div><div class="metric-value">' + escape(inputs.get("style", "Balanced")[:1]) + '</div><div class="metric-note">' + escape(inputs.get("style", "Balanced")) + ' itinerary</div></div>', unsafe_allow_html=True)
        s3.markdown('<div class="metric-card"><div class="metric-label">Transport</div><div class="metric-value">Go</div><div class="metric-note">' + escape(inputs.get("transport", "Mixed")) + '</div></div>', unsafe_allow_html=True)

        section("Itinerary")
        render_travel_plan_cards(inputs)

        cc1, cc2 = st.columns(2)
        if cc1.button("Regenerate Travel Plan", use_container_width=True):
            with st.spinner("Regenerating itinerary..."):
                st.session_state.travel_plan = generate_travel(st.session_state.travel_inputs)
            save_plan(history_title("Travel", st.session_state.travel_inputs), "Travel", st.session_state.travel_plan)
            st.rerun()
        if cc2.button("Save Itinerary", use_container_width=True):
            save_plan(history_title("Travel", inputs), "Travel", st.session_state.travel_plan)
            st.success("Itinerary saved.")
# Router
page_handlers = {
    "Home": dashboard_page,
    "Daily Task Scheduler": daily_schedule_page,
    "Travel Planner": travel_page,
    "History": history_page,
}
nav_width = 1.15 if st.session_state.sidebar_visible else 0.9
nav_col, page_col = st.columns([nav_width, 4.85], gap="large")
with nav_col:
    render_side_navigation()
with page_col:
    page_handlers[st.session_state.page]()