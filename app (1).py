import os
import json
import requests
from pathlib import Path
import streamlit as st

st.set_page_config(
    page_title="ردپای عدالت | شهر همدل",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# -----------------------------
# Theme and shared styling
MAP_IMAGE = Path(__file__).parent / "assets" / "city_map.webp"
# -----------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;500;600;700;800&display=swap');

:root {
  --teal: #4C9B91;
  --teal-dark: #326F69;
  --gold: #E9B96E;
  --cream: #F4EBDD;
  --sky: #8CA9C0;
  --coral: #D98F83;
  --olive: #536C61;
  --ink: #263B3A;
  --muted: #687A75;
  --paper: #FFFCF6;
}
html, body, [class*="css"], [data-testid="stAppViewContainer"] {
  font-family: 'Vazirmatn', sans-serif !important;
}
.stApp {
  direction: rtl;
  background:
    radial-gradient(circle at 8% 5%, rgba(233,185,110,.15), transparent 24rem),
    linear-gradient(180deg, #F8F4EB 0%, #F3F7F3 100%);
  color: var(--ink);
}
[data-testid="stMarkdownContainer"] { direction: rtl; text-align: right; }
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li { line-height: 1.9; }
div[data-testid="stTextInput"] input,
div[data-testid="stTextArea"] textarea { direction: rtl; text-align: right; }
.block-container { max-width: 1250px; padding-top: 1.2rem; padding-bottom: 3rem; }
header[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }

.topbar {
  display:flex; align-items:center; justify-content:space-between; gap:1rem;
  padding:.75rem 1.1rem; margin-bottom:1rem;
  background:rgba(255,252,246,.92); border:1px solid #E8E3D8;
  border-radius:18px; box-shadow:0 5px 18px rgba(54,78,69,.05);
}
.brand {font-size:1.18rem;font-weight:800;color:#326F69;}
.brand small {display:block;font-size:.72rem;font-weight:500;color:#71817A;}
.profile-pill {
  display:inline-block;background:#EAF2ED;border:1px solid #D7E6DC;
  color:#426C5C;padding:.42rem .8rem;border-radius:999px;font-size:.85rem;
}
.hero {
  position:relative; overflow:hidden; padding:2rem 2rem 1.8rem;
  border-radius:26px; color:#263B3A;
  background:linear-gradient(115deg, #E5F0E9 0%, #F7EBD5 58%, #F6E2D9 100%);
  border:1px solid rgba(91,130,112,.15);
  box-shadow:0 12px 30px rgba(65,94,79,.08);
}
.hero h1 {font-size:2.25rem;line-height:1.45;margin:0;color:#315F58;}
.hero p {font-size:1rem;max-width:720px;color:#526B63;margin:.55rem 0 0;}
.hero-tag {
  display:inline-block;background:rgba(255,255,255,.72);color:#52796D;
  border:1px solid rgba(82,121,109,.18);border-radius:999px;
  padding:.35rem .8rem;font-size:.78rem;margin-bottom:.65rem;
}
.hero-art {
  float:left; font-size:5.4rem; line-height:1.1; padding:.5rem 1rem;
  filter:drop-shadow(0 8px 7px rgba(70,90,75,.12));
}
.section-title {font-size:1.25rem;font-weight:800;color:#315F58;margin:.6rem 0 .2rem;}
.section-sub {color:#71817A;font-size:.88rem;margin-bottom:.8rem;}
.zone-card {
  background:rgba(255,252,246,.95); border:1px solid #E6E3D8;
  border-radius:18px; padding:1rem; min-height:150px;
  box-shadow:0 5px 16px rgba(60,85,72,.045);
}
.zone-icon {font-size:2rem;margin-bottom:.35rem;}
.zone-name {font-weight:800;color:#355F57;font-size:1rem;}
.zone-desc {color:#71817A;font-size:.82rem;line-height:1.7;}
.mission-card {
  background:#FFFCF6;border:1px solid #E7DFCF;border-radius:20px;
  padding:1.15rem 1.25rem; box-shadow:0 6px 20px rgba(75,91,75,.05);
}
.soft-note {
  background:#F1F6F1;border:1px solid #DCE9DF;border-right:4px solid #78A88E;
  padding:.85rem 1rem;border-radius:12px;line-height:1.9;color:#405E51;
}
.family-card {
  background:#FFFCF6;border:1px solid #E7E3D9;border-radius:15px;
  padding:.85rem;min-height:154px;margin-bottom:.45rem;
}
.family-title {font-weight:800;color:#355F57;}
.family-meta {font-size:.78rem;color:#788780;}
.family-detail {font-size:.85rem;line-height:1.8;color:#4E625B;margin-top:.35rem;}
.stat {
  background:#FFFCF6;border:1px solid #E6E3D8;border-radius:16px;
  padding:1rem;text-align:center;min-height:104px;
}
.stat strong {display:block;font-size:1.55rem;color:#326F69;}
.stat span {font-size:.8rem;color:#71817A;}
.character {
  background:rgba(255,252,246,.92);border:1px solid #E7E3D9;border-radius:18px;
  padding:1rem;text-align:center;height:100%;
}
.character .avatar {font-size:3.2rem;}
.character b {display:block;color:#355F57;margin:.3rem 0;}
.character small {color:#71817A;line-height:1.7;}
div.stButton > button {
  border-radius:13px;border:1px solid #D9E4DA;background:#EAF2ED;color:#315F58;
  font-weight:700;min-height:2.8rem;
}
div.stButton > button[kind="primary"] {
  background:#4C9B91;color:white;border:1px solid #4C9B91;
}
div.stButton > button:hover {border-color:#4C9B91;color:#315F58;}
div.stButton > button[kind="primary"]:hover {background:#397F77;color:white;}
[data-testid="stMetric"] {
  background:#FFFCF6;padding:1rem;border:1px solid #E7E3D9;border-radius:15px;
}
hr {border-color:#E7E3D9;}

.map-frame {
  background:#fffaf0; border:1px solid #e8dfcd; border-radius:24px;
  padding:.55rem; box-shadow:0 14px 34px rgba(61,78,63,.12); overflow:hidden;
}
.map-caption {display:flex;justify-content:space-between;align-items:center;gap:1rem;
  padding:.8rem 1rem .45rem;color:#315f58;font-weight:800;}
.map-caption small {font-weight:500;color:#77867e;}
.world-intro {background:linear-gradient(120deg,#e5f1e9,#fff1dc);border:1px solid #dce7dc;
  border-radius:20px;padding:1rem 1.25rem;margin:.6rem 0 1rem;}
.world-intro h2 {color:#315f58;margin:0 0 .25rem;font-size:1.25rem;}
.world-intro p {color:#64776e;margin:0;line-height:1.9;}
.location-card {background:#fffdf8;border:1px solid #e8e2d6;border-radius:18px;
  padding:1rem;min-height:178px;box-shadow:0 5px 16px rgba(60,85,72,.045);}
.location-card .loc-icon {font-size:2.1rem;line-height:1.3;}
.location-card .loc-title {font-weight:800;color:#315f58;margin:.35rem 0;}
.location-card .loc-desc {font-size:.82rem;line-height:1.8;color:#687a72;min-height:52px;}
.location-card .loc-status {font-size:.75rem;color:#9b7950;margin-top:.45rem;}
.quest-strip {display:flex;gap:.65rem;flex-wrap:wrap;margin:.65rem 0 1rem;}
.quest-chip {background:#eef4ed;border:1px solid #dce8dc;color:#426c5c;border-radius:999px;
  padding:.35rem .75rem;font-size:.78rem;}
.character-row {display:flex;align-items:center;gap:.8rem;background:#fffdf8;border:1px solid #e8e2d6;
  border-radius:16px;padding:.8rem 1rem;margin:.45rem 0;}
.character-row .avatar {font-size:2.2rem;}
.character-row b {color:#315f58;display:block;}
.character-row small {color:#71817a;line-height:1.7;}
@media (max-width: 700px) {
 .hero {padding:1.2rem;} .hero h1 {font-size:1.55rem;}
 .map-caption {display:block;} .map-caption small {display:block;margin-top:.25rem;}
}

</style>
""", unsafe_allow_html=True)

# -----------------------------
# Scenario data (fictional)
# -----------------------------
FAMILIES = [
    {"id": 1, "name": "خانواده آفتاب", "members": 4, "need": 5, "detail": "درآمد خانواده قطع شده و ذخیره غذایی آن‌ها تقریباً تمام شده است.", "urgent": True},
    {"id": 2, "name": "خانواده باران", "members": 3, "need": 3, "detail": "درآمد کم و ناپایدار دارند؛ برای تأمین مایحتاج این هفته مشکل دارند.", "urgent": False},
    {"id": 3, "name": "خانواده سپیدار", "members": 5, "need": 4, "detail": "یکی از اعضای خانواده به داروی ضروری و هزینه درمان نیاز دارد.", "urgent": True},
    {"id": 4, "name": "خانواده نارون", "members": 2, "need": 2, "detail": "درآمد محدود دارند، اما برای چند روز ذخیره غذایی دارند.", "urgent": False},
    {"id": 5, "name": "خانواده چشمه", "members": 6, "need": 5, "detail": "خانواده پرجمعیت است و سرپرست آن اخیراً شغلش را از دست داده است.", "urgent": True},
    {"id": 6, "name": "خانواده مهتاب", "members": 3, "need": 4, "detail": "هزینه غیرمنتظره مسکن بخش زیادی از درآمدشان را مصرف کرده است.", "urgent": False},
    {"id": 7, "name": "خانواده بهار", "members": 4, "need": 3, "detail": "درآمد ثابت اما ناکافی دارند و برای خرید مواد غذایی دچار کمبودند.", "urgent": False},
    {"id": 8, "name": "خانواده نیلوفر", "members": 2, "need": 4, "detail": "یکی از اعضا بیمار است و خانواده توان تأمین هم‌زمان دارو و غذا را ندارد.", "urgent": True},
]

ZONES = [
    ("🏘️", "میدان همدلی", "محل دیدار، گفت‌وگو و آغاز ماجراها", "باز"),
    ("🛍️", "بازار روایت‌ها", "خبرها را بررسی کن و شایعه را از واقعیت جدا کن", "به‌زودی"),
    ("📚", "کتابخانه دانایی", "سرنخ‌ها را پیدا کن و اطلاعات را کنار هم بگذار", "به‌زودی"),
    ("🌳", "باغ گفت‌وگو", "راه‌حل‌های متفاوت را بشنو و منصفانه فکر کن", "به‌زودی"),
    ("🌉", "پل همکاری", "با همکاری دیگران از چالش‌ها عبور کن", "به‌زودی"),
    ("🔭", "رصدخانه آینده", "پیامد تصمیم‌های امروز را در آینده ببین", "به‌زودی"),
]

def init_state():
    defaults = {
        "page": "home",
        "selected_ids": [],
        "phase": 1,
        "decision_text": "",
        "analysis": None,
        "confirmed": False,
        "api_key": os.getenv("OPENAI_API_KEY", ""),
        "base_url": os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        "player_name": "ماجراجو",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

init_state()

def reset_mission():
    for key, value in {
        "selected_ids": [], "phase": 1, "decision_text": "",
        "analysis": None, "confirmed": False
    }.items():
        st.session_state[key] = value

def calculate(ids, phase):
    selected = set(ids)
    data = [dict(x) for x in FAMILIES]
    if phase == 2:
        for f in data:
            if f["id"] == 2:
                f["need"], f["urgent"] = 1, False
            if f["id"] == 4:
                f["need"], f["urgent"] = 4, True
    served = [f for f in data if f["id"] in selected]
    urgent_total = sum(1 for f in data if f["urgent"])
    urgent_served = sum(1 for f in served if f["urgent"])
    return {
        "count": len(served),
        "urgent_served": urgent_served,
        "urgent_total": urgent_total,
        "need_points": sum(f["need"] for f in served),
        "uncovered_urgent": urgent_total - urgent_served,
        "served_names": [f["name"] for f in served],
    }

def call_ai(user_text):
    cfg = {
        "key": st.session_state.api_key,
        "base": st.session_state.base_url.rstrip("/"),
        "model": st.session_state.model,
    }
    if not cfg["key"]:
        return None, "کلید API تنظیم نشده است. می‌توانی انتخاب خانواده‌ها را دستی انجام بدهی."
    system = """تو دستیار آموزشی تحلیل تصمیم هستی، نه قاضی اخلاقی.
از متن کاربر فقط شناسه خانواده‌هایی را که قصد تخصیص بسته به آن‌ها دارد استخراج کن.
شناسه‌ها فقط عددهای 1 تا 8؛ حداکثر 6 خانواده؛ موارد تکراری حذف شوند.
اگر متن مبهم است در clarification سؤال بنویس.
فقط JSON با ساختار زیر برگردان:
{"selected_ids":[1,2],"reason_summary":"خلاصه استدلال","assumptions":["فرض‌ها"],"clarification":""}
هیچ خانواده‌ای را خودسرانه اضافه نکن."""
    payload = {
        "model": cfg["model"], "temperature": 0.1,
        "response_format": {"type": "json_object"},
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": user_text}]
    }
    try:
        response = requests.post(
            cfg["base"] + "/chat/completions",
            headers={"Authorization": f"Bearer {cfg['key']}", "Content-Type": "application/json"},
            json=payload, timeout=35
        )
        response.raise_for_status()
        data = response.json()["choices"][0]["message"]["content"]
        data = json.loads(data)
        ids = []
        for item in data.get("selected_ids", []):
            try:
                n = int(item)
                if 1 <= n <= 8 and n not in ids:
                    ids.append(n)
            except (ValueError, TypeError):
                pass
        data["selected_ids"] = ids[:6]
        return data, None
    except Exception as exc:
        return None, f"ارتباط با سرویس هوش مصنوعی ناموفق بود: {exc}"

def go(page):
    st.session_state.page = page
    st.rerun()

# -----------------------------
# Top navigation
# -----------------------------
nav1, nav2, nav3 = st.columns([2.2, 1, 1])
with nav1:
    st.markdown('<div class="topbar"><div class="brand">🌱 ردپای عدالت <small>شهر همدل | هر انتخاب، اثری دارد</small></div><span class="profile-pill">ماجراجوی شهر ✨</span></div>', unsafe_allow_html=True)
with nav2:
    if st.button("🏡 خانه", use_container_width=True):
        go("home")
with nav3:
    if st.button("🗺️ نقشه شهر", use_container_width=True):
        go("map")

# -----------------------------
# Sidebar settings
# -----------------------------
with st.sidebar:
    st.markdown("### ⚙️ تنظیمات بازی")
    st.text_input("نام بازیکن", key="player_name")
    st.caption("تنظیمات تحلیل‌گر هوشمند داخل صفحه مأموریت قرار دارد. برای نمایش عمومی، کلید API را در Secrets نگه دار و هرگز داخل مخزن عمومی ننویس.")
    st.divider()
    if st.button("شروع دوباره مأموریت", use_container_width=True):
        reset_mission()
        go("mission")

# -----------------------------
# HOME
# -----------------------------
if st.session_state.page == "home":
    st.markdown("""
    <section class="hero">
      <div class="hero-art">🧭</div>
      <span class="hero-tag">ماجراجویی، همدلی و انتخاب‌های هوشمندانه</span>
      <h1>به شهر همدل خوش آمدی!</h1>
      <p>شهری پر از آدم‌ها، قصه‌ها و انتخاب‌ها. همراه رایا، آرمان و نشان محله‌ها را کشف کن، سرنخ‌ها را پیدا کن و ببین تصمیم‌هایت چه اثری بر زندگی دیگران می‌گذارند.</p>
    </section>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">🗺️ نگاهی به شهر همدل</div><div class="section-sub">از میدان مرکزی تا باغ‌ها و بازارهای شهر؛ هر گوشه یک ماجرای تازه دارد.</div>', unsafe_allow_html=True)
    if MAP_IMAGE.exists():
        st.markdown('<div class="map-frame"><div class="map-caption"><span>🌿 شهر همدل</span><small>یک شهر خیالی با حال‌وهوای ایرانی و فضایی دوستانه برای همه</small></div>', unsafe_allow_html=True)
        st.image(str(MAP_IMAGE), use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.warning("تصویر نقشه پیدا نشد. پوشه assets را همراه app.py بارگذاری کن.")

    st.markdown('<div class="quest-strip"><span class="quest-chip">🧩 معما و تصمیم‌گیری</span><span class="quest-chip">🤝 همکاری و گفت‌وگو</span><span class="quest-chip">🔎 کشف سرنخ‌ها</span><span class="quest-chip">🌱 پیامد انتخاب‌ها</span></div>', unsafe_allow_html=True)
    left, right = st.columns([1.25, 1])
    with left:
        st.markdown("""
        <div class="mission-card">
          <div class="section-title">🎯 مأموریت اول: شش بسته برای هشت خانواده</div>
          <p>گروه همیاری شهر فقط شش بسته کمک دارد، اما هشت خانواده درخواست کمک داده‌اند. اطلاعات را بررسی کن، تصمیم بگیر و بعد از شنیدن خبرهای تازه، دوباره فکر کن.</p>
          <div class="family-meta">۷ تا ۱۰ دقیقه · همدلی، تحلیل و تصمیم‌گیری</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("شروع مأموریت اول", type="primary", use_container_width=True):
            go("mission")
    with right:
        st.markdown("""
        <div class="soft-note"><b>قانون شهر همدل</b><br>هیچ‌کس به‌خاطر ظاهر، خانواده یا توانایی‌هایش از دیگری برتر نیست. اینجا هرکس می‌تواند چیزی یاد بدهد و چیزی یاد بگیرد.</div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">دوست‌های همراه تو</div><div class="section-sub">هرکدام نگاه متفاوتی دارند؛ اما تصمیم نهایی همیشه با خود بازیکن است.</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown('<div class="character"><div class="avatar">🧕🏻</div><b>رایا</b><small>کنجکاو و دقیق؛ سرنخ‌هایی را می‌بیند که شاید از چشم بقیه پنهان بماند.</small></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="character"><div class="avatar">🧑🏻‍🦱</div><b>آرمان</b><small>اهل گفت‌وگو و استدلال؛ چند راه‌حل را کنار هم بررسی می‌کند.</small></div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="character"><div class="avatar">🤖</div><b>نشان</b><small>همراه کوچک و شوخ‌طبع؛ اطلاعات را مرتب می‌کند و سؤال‌های خوب می‌پرسد.</small></div>', unsafe_allow_html=True)

# -----------------------------
# MAP
# -----------------------------
elif st.session_state.page == "map":
    st.markdown('<div class="section-title">🗺️ نقشه شهر همدل</div><div class="section-sub">روی تصویر شهر را ببین و از میان منطقه‌های زیر وارد ماجراجویی شو. فعلاً میدان همدلی باز است و بقیه محله‌ها در نقشه مسیر توسعه بازی قرار دارند.</div>', unsafe_allow_html=True)
    st.markdown('<div class="world-intro"><h2>🌤️ به شهر همدل رسیدی!</h2><p>شهری خیالی با الهام از معماری ایرانی؛ پر از کوچه‌های امن، میدان‌های عمومی، باغ‌ها و مکان‌هایی برای یادگیری و همکاری. فضای شهر برای همه کودکان و نوجوانان طراحی شده و هیچ گروهی بر گروه دیگر برتری ندارد.</p></div>', unsafe_allow_html=True)
    if MAP_IMAGE.exists():
        st.markdown('<div class="map-frame"><div class="map-caption"><span>🌳 نمای شهر همدل</span><small>نقشه تصویری جهان بازی · نسخه نخست</small></div>', unsafe_allow_html=True)
        st.image(str(MAP_IMAGE), use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.error("فایل assets/city_map.webp در مخزن پیدا نشد. هر دو فایل app.py و city_map.webp را بارگذاری کن.")

    st.markdown('<div class="section-title">مقصدت را انتخاب کن</div><div class="section-sub">هر منطقه برای تمرین یک مهارت طراحی شده است.</div>', unsafe_allow_html=True)
    zone_details = [
        ("🏘️", "میدان همدلی", "نقطه شروع شهر؛ با یک مسئله واقعی‌نما روبه‌رو شو و تصمیم بگیر.", "باز", True),
        ("🛍️", "بازار روایت‌ها", "خبرها را بررسی کن و تفاوت شایعه، واقعیت و برداشت شخصی را پیدا کن.", "در فصل بعد", False),
        ("📚", "کتابخانه دانایی", "سرنخ‌ها را کنار هم بگذار و از اطلاعات ناقص نتیجه عجولانه نگیر.", "در فصل بعد", False),
        ("🌳", "باغ گفت‌وگو", "دیدگاه‌های متفاوت را بشنو و راه‌حلی پیدا کن که صدای همه شنیده شود.", "در فصل بعد", False),
        ("🌉", "پل همکاری", "با تقسیم نقش‌ها و همکاری از یک چالش گروهی عبور کن.", "در فصل بعد", False),
        ("🔭", "رصدخانه آینده", "پیامدهای کوتاه‌مدت و بلندمدت انتخاب‌ها را پیش‌بینی کن.", "در فصل بعد", False),
    ]
    for row in range(2):
        cols = st.columns(3)
        for col_index in range(3):
            i = row * 3 + col_index
            icon, name, desc, status, active = zone_details[i]
            with cols[col_index]:
                st.markdown(f'<div class="location-card"><div class="loc-icon">{icon}</div><div class="loc-title">{name}</div><div class="loc-desc">{desc}</div><div class="loc-status">● {status}</div></div>', unsafe_allow_html=True)
                if active:
                    if st.button("ورود به منطقه", key=f"map_zone_{i}", type="primary", use_container_width=True):
                        go("mission")
                else:
                    st.button("هنوز قفل است", key=f"map_zone_{i}", disabled=True, use_container_width=True)

    st.markdown('<div class="soft-note"><b>راهنمای بازی:</b> قفل بودن مناطق به معنی برتری یا کم‌اهمیت بودن آن‌ها نیست؛ فقط یعنی محتوای آن مرحله هنوز ساخته نشده است.</div>', unsafe_allow_html=True)

# -----------------------------
# MISSION
# -----------------------------
elif st.session_state.page == "mission":
    with st.expander("⚙️ تنظیمات اختیاری تحلیل‌گر هوشمند"):
        st.caption("اگر کلید API نداری، مأموریت همچنان به‌صورت دستی قابل انجام است.")
        st.text_input("آدرس پایه API", key="base_url")
        st.text_input("نام مدل", key="model")
        st.text_input("کلید API", type="password", key="api_key")
    st.markdown('<div class="section-title">🎯 مأموریت اول: شش بسته برای هشت خانواده</div><div class="section-sub">سناریوی فرضی آموزشی؛ داده‌ها ساختگی‌اند و برای تمرین تصمیم‌گیری طراحی شده‌اند.</div>', unsafe_allow_html=True)
    st.markdown('<div class="soft-note"><b>داستان مأموریت:</b> گروه همیاری شهر فقط ۶ بسته کمک دارد، اما ۸ خانواده درخواست کمک داده‌اند. اطلاعات اولیه را بخوان و تصمیم بگیر. این اطلاعات تمام واقعیت زندگی خانواده‌ها نیست؛ فقط داده‌های در دسترس در این سناریو است.</div>', unsafe_allow_html=True)

    cols = st.columns(4)
    for i, f in enumerate(FAMILIES):
        with cols[i % 4]:
            urgency = "نیاز فوری در اطلاعات فعلی" if f["urgent"] else "فوریت کمتر در اطلاعات فعلی"
            st.markdown(f"""
            <div class="family-card">
              <div class="family-title">🏠 {f['name']}</div>
              <div class="family-meta">{f['members']} نفر · {urgency}</div>
              <div class="family-detail">{f['detail']}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">۱. تصمیم و دلیل خودت را بنویس</div>', unsafe_allow_html=True)
    st.caption("به زبان خودت توضیح بده کدام خانواده‌ها را انتخاب می‌کنی و چرا. لازم نیست از اصطلاحات تخصصی استفاده کنی.")
    st.text_area("استدلال تو", key="decision_text", height=110,
                 placeholder="مثلاً خانواده‌هایی را انتخاب می‌کنم که نیاز فوری‌تری دارند؛ اما تعداد اعضا و نوع نیاز را هم در نظر می‌گیرم...")
    a, b = st.columns(2)
    with a:
        if st.button("کمک گرفتن از تحلیل‌گر هوشمند", type="primary", use_container_width=True):
            if not st.session_state.decision_text.strip():
                st.warning("اول تصمیم و دلیل خودت را بنویس.")
            else:
                with st.spinner("در حال بررسی متن..."):
                    result, error = call_ai(st.session_state.decision_text)
                if error:
                    st.error(error)
                else:
                    st.session_state.analysis = result
                    st.session_state.selected_ids = result["selected_ids"]
                    st.session_state.confirmed = False
                    st.rerun()
    with b:
        if st.button("انتخاب دستی خانواده‌ها", use_container_width=True):
            st.session_state.analysis = None
            st.session_state.confirmed = False
            st.info("خانواده‌ها را در بخش انتخاب مشخص کن.")

    if st.session_state.analysis:
        a = st.session_state.analysis
        st.markdown("#### برداشت تحلیل‌گر از نوشته تو")
        st.write(a.get("reason_summary", "خلاصه‌ای استخراج نشد."))
        if a.get("assumptions"):
            st.write("**فرض‌هایی که برداشت شده:**")
            for item in a["assumptions"]:
                st.write(f"- {item}")
        if a.get("clarification"):
            st.warning("برای روشن شدن تصمیمت: " + a["clarification"])
        st.caption("این فقط یک برداشت کمکی است؛ انتخاب نهایی با خود توست.")

    st.markdown('<div class="section-title">۲. انتخاب نهایی</div>', unsafe_allow_html=True)
    st.caption("دقیقاً ۶ خانواده را انتخاب کن. هوش مصنوعی به‌جای تو تصمیم نمی‌گیرد.")
    selected = []
    check_cols = st.columns(4)
    for i, f in enumerate(FAMILIES):
        with check_cols[i % 4]:
            default = f["id"] in st.session_state.selected_ids
            if st.checkbox(f"{f['name']}", value=default, key=f"family_choice_{f['id']}"):
                selected.append(f["id"])
    st.session_state.selected_ids = selected
    st.write(f"تعداد انتخاب‌شده: **{len(selected)} از ۶**")
    if len(selected) == 6:
        st.success("انتخابت کامل است. می‌توانی پیامدها را ببینی.")
    elif len(selected) > 6:
        st.error("بیشتر از ۶ خانواده انتخاب شده است.")
    else:
        st.info(f"هنوز {6-len(selected)} انتخاب دیگر لازم است.")

    if st.button("ثبت تصمیم و دیدن پیامدها", type="primary",
                 disabled=(len(selected) != 6), use_container_width=True):
        st.session_state.confirmed = True
        st.rerun()

    if st.session_state.confirmed:
        st.divider()
        st.markdown('<div class="section-title">۳. پیامد تصمیم تو</div>', unsafe_allow_html=True)
        result = calculate(st.session_state.selected_ids, st.session_state.phase)
        m1, m2, m3 = st.columns(3)
        with m1:
            st.markdown(f'<div class="stat"><strong>{result["count"]} از ۸</strong><span>خانواده دریافت‌کننده کمک</span></div>', unsafe_allow_html=True)
        with m2:
            st.markdown(f'<div class="stat"><strong>{result["urgent_served"]} از {result["urgent_total"]}</strong><span>نیاز فوری پوشش‌داده‌شده</span></div>', unsafe_allow_html=True)
        with m3:
            st.markdown(f'<div class="stat"><strong>{result["need_points"]}</strong><span>امتیاز نیاز در مدل این سناریو</span></div>', unsafe_allow_html=True)
        st.write("**خانواده‌های انتخاب‌شده:** " + "، ".join(result["served_names"]))
        st.markdown('<div class="soft-note"><b>یادآوری:</b> این اعداد فقط پیامد تصمیم را بر اساس داده‌ها و فرض‌های همین سناریو نشان می‌دهند. آن‌ها «نمره عدالت» نیستند و به‌تنهایی ثابت نمی‌کنند تصمیمی عادلانه یا ناعادلانه بوده است.</div>', unsafe_allow_html=True)

        if st.session_state.phase == 1:
            st.markdown("#### 📨 خبرهای تازه از شهر")
            st.info("۱) خانواده باران از یک نهاد دیگر کمک غذایی یک‌باره دریافت کرده است؛ بنابراین فوریت نیاز غذایی آن‌ها در این هفته کمتر شده است.")
            st.info("۲) خانواده نارون با یک هزینه غیرمنتظره دارو روبه‌رو شده و نیاز فوری آن‌ها افزایش یافته است.")
            st.write("این اطلاعات تازه لزوماً تصمیم قبلی تو را باطل نمی‌کند؛ اما شاید لازم باشد دوباره فکر کنی.")
            if st.button("بررسی دوباره با اطلاعات تازه", type="primary", use_container_width=True):
                st.session_state.phase = 2
                st.session_state.confirmed = False
                st.rerun()
        else:
            st.success("اطلاعات تازه وارد سناریو شد. حالا می‌توانی انتخاب‌هایت را تغییر بدهی و پیامد جدید را بررسی کنی.")
            revised = calculate(st.session_state.selected_ids, 2)
            st.write(f"با انتخاب فعلی، {revised['urgent_served']} مورد از {revised['urgent_total']} نیاز فوری پوشش داده می‌شود.")
            if st.button("بازگشت و اصلاح انتخاب‌ها", use_container_width=True):
                st.session_state.confirmed = False
                st.rerun()

    st.divider()
    if st.button("بازگشت به خانه", use_container_width=True):
        go("home")

# -----------------------------
# Footer
# -----------------------------
st.markdown("<hr>", unsafe_allow_html=True)
st.caption("ردپای عدالت | نسخه نمایشی تعاملی · داده‌های مأموریت ساختگی و آموزشی‌اند.")
