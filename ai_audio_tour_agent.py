import streamlit as st
import streamlit.components.v1 as components
import asyncio
import os
from manager import TourManager

VOICE_MAP = {
    "Friendly & Casual": "nova",
    "Professional & Detailed": "onyx",
    "Enthusiastic & Energetic": "shimmer",
}

TTS_INSTRUCTIONS = {
    "Friendly & Casual": "You are a friendly and engaging tour guide. Speak naturally and conversationally.",
    "Professional & Detailed": "You are a professional and knowledgeable tour guide. Speak clearly and authoritatively.",
    "Enthusiastic & Energetic": "You are an enthusiastic and energetic tour guide! Speak with excitement and passion.",
}

def tts(text, voice_style="Friendly & Casual"):
    from pathlib import Path
    from openai import OpenAI
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OpenAI API key not found. Please set it in the sidebar.")
    client = OpenAI(api_key=api_key)
    speech_file_path = Path(__file__).parent / f"speech_tour.mp3"
    voice = VOICE_MAP.get(voice_style, "nova")
    instructions = TTS_INSTRUCTIONS.get(voice_style, TTS_INSTRUCTIONS["Friendly & Casual"])
    response = client.audio.speech.create(model="gpt-4o-mini-tts", voice=voice, input=text, instructions=instructions)
    response.stream_to_file(speech_file_path)
    return speech_file_path

def run_async(func, *args, **kwargs):
    try:
        return asyncio.run(func(*args, **kwargs))
    except RuntimeError:
        loop = asyncio.get_event_loop()
        return loop.run_until_complete(func(*args, **kwargs))

st.set_page_config(page_title="AI Audio Tour Agent", page_icon="🎧", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700;800;900&family=Inter:wght@400;500;600;700&family=Fustat:wght@500;600;700;800&display=swap');
:root{--brand-blue:#0084FF;--brand-blue-dark:#0074E0;--neutral-900:#171717;--neutral-500:#6B7280}
.stApp{background:#FFF;font-family:"Inter",sans-serif}

/* Fix form labels - make them dark/black */
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3,
[data-testid="stMarkdownContainer"] h4,
[data-testid="stMarkdownContainer"] h5,
[data-testid="stMarkdownContainer"] h6,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] span,
[data-testid="stMarkdownContainer"] strong {
    color: #000 !important;
}

/* Fix Streamlit form labels */
.stMultiSelect label,
.stSlider label,
.stSelectbox label,
.stTextInput label,
div[data-baseweb="select"] label,
div[data-baseweb="input"] label {
    color: #000 !important;
    font-weight: 600 !important;
}

/* Fix multiselect and selectbox text */
.stMultiSelect span,
.stSelectbox span,
div[data-baseweb="select"] span {
    color: #000 !important;
}

/* Fix slider text */
.stSlider span {
    color: #000 !important;
}

/* Fix any white text in form areas */
.stForm label,
.stFormGroup label {
    color: #000 !important;
}

/* Make sure markdown headers are visible */
.stMarkdown h5 {
    color: #000 !important;
    font-weight: 600 !important;
}

.stButton>button{font-family:"Inter",sans-serif!important;border-radius:16px!important;font-weight:700!important;padding:12px 32px!important;background:#0084FF!important;border:none!important;box-shadow:0 10px 25px -5px rgba(0,132,255,0.25)!important;transition:all .3s!important}
.stButton>button:hover{background:#0074E0!important;transform:scale(1.02)!important}
#MainMenu{visibility:hidden}footer{visibility:hidden}header{visibility:hidden}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("🔑 Settings")
    api_key = st.text_input("OpenAI API Key:", type="password")
    if api_key:
        os.environ["OPENAI_API_KEY"] = api_key
        st.session_state["OPENAI_API_KEY"] = api_key
        st.success("API key saved!")

hero_html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700;800;900&family=Inter:wght@400;500;600;700&family=Fustat:wght@500;600;700;800&display=swap" rel="stylesheet">
<style>
*{margin:0;padding:0;box-sizing:border-box}
:root{--brand:#0084FF;--brand-dark:#0074E0;--brand-deep:#0066CC;--n900:#171717;--n500:#6B7280}
body{font-family:"Inter",sans-serif;background:#fff;overflow-x:hidden}

.navbar{position:fixed;top:30px;left:0;right:0;z-index:9999;display:flex;justify-content:center;padding:0 16px;pointer-events:none}
.navbar-inner{width:100%;max-width:1280px;height:48px;border-radius:16px;background:linear-gradient(135deg,rgba(255,255,255,0.75),rgba(255,255,255,0.45));backdrop-filter:blur(30px);-webkit-backdrop-filter:blur(30px);border:1px solid rgba(255,255,255,0.7);display:flex;align-items:center;justify-content:space-between;padding:0 24px;pointer-events:auto;box-shadow:0 4px 24px rgba(0,0,0,0.04);animation:navSlide .6s cubic-bezier(.16,1,.3,1) both}
@keyframes navSlide{from{opacity:0;transform:translateY(-20px)}to{opacity:1;transform:translateY(0)}}
.nav-brand{display:flex;align-items:center;gap:8px;font-family:"Fustat",sans-serif;font-weight:800;font-size:22px;color:#000;letter-spacing:-.5px}
.nav-brand svg{width:24px;height:24px;color:var(--brand)}
.nav-links{display:flex;align-items:center;gap:32px;list-style:none}
.nav-links a{font-size:14px;font-weight:500;color:rgba(0,0,0,.6);text-decoration:none;transition:color .2s}
.nav-links a:hover{color:#000}
.nav-cta{display:flex;align-items:center;gap:8px;height:36px;padding:0 20px;background:rgba(0,0,0,.05);border:1px solid rgba(0,0,0,.1);border-radius:12px;font-size:14px;font-weight:600;color:#000;cursor:pointer;transition:all .2s}
.nav-cta:hover{background:rgba(0,0,0,.1);box-shadow:0 4px 12px rgba(0,0,0,.08)}
.mobile-menu-btn{display:none;width:36px;height:36px;border-radius:10px;background:rgba(0,0,0,.05);border:1px solid rgba(0,0,0,.1);cursor:pointer;align-items:center;justify-content:center}
.mobile-drawer{display:none;position:fixed;top:0;right:0;width:260px;height:100vh;background:rgba(255,255,255,.95);backdrop-filter:blur(40px);border-left:1px solid rgba(0,0,0,.1);z-index:10000;flex-direction:column;padding:80px 32px 32px;transform:translateX(100%);transition:transform .3s cubic-bezier(.16,1,.3,1)}
.mobile-drawer.open{transform:translateX(0)}
.mobile-drawer a{display:block;padding:16px 0;font-size:16px;font-weight:500;color:rgba(0,0,0,.7);text-decoration:none;border-bottom:1px solid rgba(0,0,0,.05)}
.mobile-drawer .close-btn{position:absolute;top:24px;right:24px;width:32px;height:32px;border:none;background:rgba(0,0,0,.05);border-radius:8px;cursor:pointer;display:flex;align-items:center;justify-content:center}

@media(max-width:768px){
.nav-links{display:none}
.nav-cta{display:none}
.mobile-menu-btn{display:flex}
}

.hero{position:relative;padding:100px 0 60px;min-height:85vh;display:flex;align-items:center;overflow:hidden}
.hero-glow1{position:absolute;top:30%;left:20%;width:420px;height:420px;background:radial-gradient(circle,rgba(96,177,255,.2),transparent 70%);border-radius:50%;filter:blur(110px);animation:pulse 7s ease-in-out infinite;z-index:0}
.hero-glow2{position:absolute;top:20%;right:15%;width:350px;height:350px;background:radial-gradient(circle,rgba(49,154,255,.2),transparent 70%);border-radius:50%;filter:blur(100px);animation:pulse 8s ease-in-out infinite reverse;z-index:0}
@keyframes pulse{0%,100%{transform:scale(1);opacity:.8}50%{transform:scale(1.1);opacity:1}}

.hero-grid{max-width:1280px;margin:0 auto;padding:0 40px;display:grid;grid-template-columns:1fr;gap:40px;position:relative;z-index:1;width:100%}
@media(min-width:1024px){.hero-grid{grid-template-columns:5fr 7fr;gap:48px}}

.hero-left{display:flex;flex-direction:column;justify-content:center;align-items:flex-start;text-align:left;animation:slideUp .9s cubic-bezier(.16,1,.3,1) both}
.hero-right{position:relative;display:flex;align-items:center;justify-content:center;padding:40px 0;animation:slideUp .9s cubic-bezier(.16,1,.3,1) .2s both}
@keyframes slideUp{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:translateY(0)}}

.social-badge{display:inline-flex;align-items:center;gap:12px;padding:6px 14px;background:rgba(0,0,0,.05);border:1px solid rgba(0,0,0,.05);border-radius:100px;margin-bottom:24px;box-shadow:0 1px 2px rgba(0,0,0,.04)}
.avatars{display:flex}
.avatars img{width:24px;height:24px;border-radius:50%;border:1.5px solid #fff;object-fit:cover;margin-left:-8px}
.avatars img:first-child{margin-left:0}
.social-badge span{font-size:12px;color:rgba(0,0,0,.8)}
.social-badge strong{color:var(--n900)}

.hero-title{font-family:"Outfit",sans-serif;font-weight:900;font-size:44px;line-height:1.08;letter-spacing:-3px;color:#000}
@media(min-width:640px){.hero-title{font-size:52px}}
@media(min-width:1024px){.hero-title{font-size:60px}}

.hero-desc{font-size:18px;color:rgba(0,0,0,.6);letter-spacing:-.5px;line-height:1.6;margin-top:20px;max-width:480px}

.hero-btns{display:flex;flex-wrap:wrap;align-items:center;gap:24px;margin-top:32px}
.btn-try{display:flex;align-items:center;gap:16px;padding:8px 8px 8px 24px;background:var(--brand);border:none;border-radius:16px;color:#fff;font-size:15px;font-weight:700;cursor:pointer;transition:all .3s;box-shadow:inset 0 4px 4px rgba(255,255,255,.35),0 10px 25px -5px rgba(0,132,255,.25)}
.btn-try:hover{background:var(--brand-dark);transform:scale(1.02)}
.btn-try:active{transform:scale(.98)}
.btn-try-arrow{width:32px;height:32px;background:#fff;border-radius:50%;display:flex;align-items:center;justify-content:center;color:var(--brand);transition:transform .3s}
.btn-try:hover .btn-try-arrow{transform:translateX(4px)}

.btn-demo{display:flex;align-items:center;gap:8px;color:var(--brand);font-size:15px;font-weight:700;background:none;border:none;cursor:pointer;transition:color .2s}
.btn-demo:hover{color:var(--brand-dark)}
.btn-demo-icon{width:36px;height:36px;background:#EFF6FF;border:1px solid #DBEAFE;border-radius:50%;display:flex;align-items:center;justify-content:center;transition:background .2s}
.btn-demo:hover .btn-demo-icon{background:#DBEAFE}

.orbit{position:absolute;width:620px;height:620px;top:50%;left:50%;transform:translate(-50%,-52%);z-index:0}
.orbit svg{width:100%;height:100%;opacity:.35}
.orbit-pulse{position:absolute;top:30%;left:20%;width:420px;height:420px;background:rgba(96,177,255,.15);border-radius:50%;filter:blur(110px);animation:pulse 7s ease-in-out infinite;z-index:-1}

.hero-img-wrap{position:relative;width:100%;max-width:500px;z-index:1}
.hero-img{width:100%;border-radius:24px;display:block;filter:brightness(1.02) contrast(1.04)}

.float-card{position:absolute;display:flex;align-items:center;gap:12px;padding:12px 20px;background:linear-gradient(135deg,rgba(255,255,255,.75),rgba(255,255,255,.45));backdrop-filter:blur(20px);-webkit-backdrop-filter:blur(20px);border:1px solid rgba(255,255,255,.7);border-radius:20px;z-index:10;pointer-events:auto;box-shadow:0 12px 32px -4px rgba(0,0,0,.08);transition:transform .3s}
.float-card:hover{transform:scale(1.05)!important}
.float-icon{width:40px;height:40px;border-radius:12px;display:flex;align-items:center;justify-content:center;color:#fff;flex-shrink:0}
.float-text{display:flex;flex-direction:column;text-align:left}
.float-primary{font-size:13px;font-weight:900;color:var(--n900);letter-spacing:-.3px}
.float-secondary{font-size:10px;font-weight:600;color:var(--n500);margin-top:2px}

.card-write{top:18%;right:-16px;animation:float1 5s ease-in-out infinite}
.card-write .float-icon{background:linear-gradient(135deg,var(--brand),var(--brand-deep));box-shadow:0 4px 12px rgba(0,132,255,.3)}
.card-summarize{top:48%;left:-24px;animation:float2 5.5s ease-in-out infinite}
.card-summarize .float-icon{background:linear-gradient(135deg,#10B981,#059669);box-shadow:0 4px 12px rgba(16,185,129,.3)}
.card-todo{bottom:18%;right:-12px;animation:float3 4.8s ease-in-out infinite}
.card-todo .float-icon{background:linear-gradient(135deg,#9333EA,#7E22CE);box-shadow:0 4px 12px rgba(147,51,234,.3)}

@keyframes float1{0%,100%{transform:translateY(0) translateX(0) rotate(0)}50%{transform:translateY(-8px) translateX(2px) rotate(1deg)}}
@keyframes float2{0%,100%{transform:translateY(0) translateX(0) rotate(0)}50%{transform:translateY(8px) translateX(-2px) rotate(-1deg)}}
@keyframes float3{0%,100%{transform:translateY(0) translateX(0) rotate(0)}50%{transform:translateY(-10px) translateX(-1px) rotate(1.5deg)}}
</style>
</head>
<body>

<nav class="navbar">
<div class="navbar-inner">
<div class="nav-brand">
<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2a4 4 0 0 1 4 4v2a4 4 0 0 1-8 0V6a4 4 0 0 1 4-4z"/><path d="M16 14h.01M8 14h.01M12 14v7M8 18h8"/></svg>
Audigo.
</div>
<ul class="nav-links">
<li><a href="#">Home</a></li>
<li><a href="#features">Features</a></li>
<li><a href="#company">Company</a></li>
<li><a href="#pricing">Pricing</a></li>
</ul>
<button class="nav-cta">
Get Started
<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 12h14M12 5l7 7-7 7"/></svg>
</button>
<button class="mobile-menu-btn" onclick="document.querySelector('.mobile-drawer').classList.add('open')">
<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
</button>
</div>
</nav>

<div class="mobile-drawer">
<button class="close-btn" onclick="this.parentElement.classList.remove('open')">
<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 6L6 18M6 6l12 12"/></svg>
</button>
<a href="#">Home</a>
<a href="#features">Features</a>
<a href="#company">Company</a>
<a href="#pricing">Pricing</a>
</div>

<section class="hero">
<div class="hero-glow1"></div>
<div class="hero-glow2"></div>
<div class="hero-grid">

<div class="hero-left">
<div class="social-badge">
<div class="avatars">
<img src="https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=80&h=80&fit=crop&crop=face" alt="">
<img src="https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=80&h=80&fit=crop&crop=face" alt="">
<img src="https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=80&h=80&fit=crop&crop=face" alt="">
<img src="https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=80&h=80&fit=crop&crop=face" alt="">
</div>
<span>Trusted by <strong>100+ users</strong> worldwide</span>
</div>
<h1 class="hero-title">Your All in One<br/>Audigo.</h1>
<p class="hero-desc">Ask questions, get answers, automate tasks, and boost your productivity with the power of AI.</p>
<div class="hero-btns">
<button class="btn-try">
Try Audigo.
<span class="btn-try-arrow">
<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M9 18l6-6-6-6"/></svg>
</span>
</button>
<button class="btn-demo">
<span class="btn-demo-icon">
<svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><polygon points="5 3 19 12 5 21 5 3"/></svg>
</span>
Watch Demo
</button>
</div>
</div>

<div class="hero-right">
<div class="orbit-pulse"></div>
<div class="orbit">
<svg viewBox="0 0 620 620" fill="none">
<circle cx="310" cy="310" r="309" stroke="url(#grad1)" stroke-width="1" stroke-dasharray="4 8"/>
<circle cx="310" cy="310" r="239" stroke="url(#grad2)" stroke-width="1" stroke-dasharray="6 12"/>
<circle cx="310" cy="310" r="169" stroke="url(#grad1)" stroke-width="1" stroke-dasharray="2 6"/>
<defs>
<linearGradient id="grad1" x1="0" y1="0" x2="620" y2="620"><stop stop-color="#60B1FF"/><stop offset="1" stop-color="#319AFF"/></linearGradient>
<linearGradient id="grad2" x1="620" y1="0" x2="0" y2="620"><stop stop-color="#319AFF"/><stop offset="1" stop-color="#60B1FF"/></linearGradient>
</defs>
</svg>
</div>
<div class="hero-img-wrap">
<img src="https://images.unsplash.com/photo-1469474968028-56623f02e42e?w=800&h=600&fit=crop" alt="Scenic" class="hero-img">

<div class="float-card card-write">
<div class="float-icon">
<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M17 3a2.83 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/></svg>
</div>
<div class="float-text">
<span class="float-primary">Write an email</span>
<span class="float-secondary">for meeting</span>
</div>
</div>

<div class="float-card card-summarize">
<div class="float-icon">
<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>
</div>
<div class="float-text">
<span class="float-primary">Summarize</span>
<span class="float-secondary">this document</span>
</div>
</div>

<div class="float-card card-todo">
<div class="float-icon">
<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><polyline points="20 6 9 17 4 12"/></svg>
</div>
<div class="float-text">
<span class="float-primary">Create a to-do list</span>
<span class="float-secondary">for today</span>
</div>
</div>

</div>
</div>

</div>
</section>

</body>
</html>"""

components.html(hero_html, height=750, scrolling=False)

st.markdown("""
<div style="text-align:center;padding:60px 0 20px">
<h2 style="font-family:'Outfit',sans-serif;font-weight:800;font-size:36px;letter-spacing:-2px;color:#000;margin-bottom:12px">Create Your Perfect Tour</h2>
<p style="font-size:16px;color:#6B7280;max-width:500px;margin:0 auto">Tell us where you'd like to go and what interests you. Our AI will craft a personalized audio experience.</p>
</div>
""", unsafe_allow_html=True)

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("##### 📍 Where would you like to explore?")
    location = st.text_input("Location", placeholder="Enter a city, landmark, or location...", label_visibility="collapsed")
    st.markdown("##### 🎯 What interests you?")
    interests = st.multiselect("Interests", options=["History", "Architecture", "Culinary", "Culture"], default=["History", "Architecture"], label_visibility="collapsed")

with col2:
    st.markdown("##### ⏱️ Tour Duration")
    duration = st.slider("Duration", min_value=5, max_value=60, value=10, step=5, label_visibility="collapsed")
    st.markdown("##### 🎙️ Voice Style")
    voice_style = st.selectbox("Voice", options=["Friendly & Casual", "Professional & Detailed", "Enthusiastic & Energetic"], label_visibility="collapsed")

st.markdown("<br>", unsafe_allow_html=True)
generate_clicked = st.button("🎧 Generate Tour", type="primary", use_container_width=True)

if generate_clicked:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        st.error("Please enter your OpenAI API key in the sidebar.")
    elif not location:
        st.error("Please enter a location.")
    elif not interests:
        st.error("Please select at least one interest.")
    else:
        with st.spinner(f"Creating your personalized tour of {location}..."):
            try:
                mgr = TourManager()
                final_tour = run_async(mgr.run, location, interests, duration)
                with st.expander("📝 Tour Content", expanded=True):
                    st.markdown(final_tour)
                with st.spinner("🎙️ Generating audio tour..."):
                    progress_bar = st.progress(0)
                    tour_audio = tts(final_tour, voice_style)
                    progress_bar.progress(100)
                st.markdown("### 🎧 Listen to Your Tour")
                st.audio(tour_audio, format="audio/mp3")
                with open(tour_audio, "rb") as file:
                    st.download_button(label="📥 Download Audio Tour", data=file, file_name=f"{location.lower().replace(' ', '_')}_tour.mp3", mime="audio/mp3")
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")
                st.info("Please check your API key and try again.")
