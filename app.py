import os
import json
import re
from typing import Any
import requests
import streamlit as st

st.set_page_config(page_title="ردپای عدالت", page_icon="⚖️", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], [data-testid="stAppViewContainer"] {
    font-family: 'Vazirmatn', sans-serif;
}
.stApp { direction: rtl; }
[data-testid="stMarkdownContainer"] { direction: rtl; text-align: right; }
div[data-testid="stTextArea"] textarea { direction: rtl; text-align: right; }
div[data-testid="stTextInput"] input { direction: rtl; text-align: right; }
.hero {
    padding: 1.4rem 1.6rem; border-radius: 18px;
    background: linear-gradient(120deg, #132c3e, #24556a);
    color: white; margin-bottom: 1.2rem;
}
.hero h1 { color: white; font-size: 2rem; margin: 0 0 .4rem 0; }
.hero p { color: #e3eef2; margin: 0; line-height: 1.9; }
.metric-card {
    background: #f3f6f7; border: 1px solid #dce5e8; border-radius: 14px;
    padding: 1rem; min-height: 112px; color: #132c3e;
}
.metric-number { font-size: 1.8rem; font-weight: 800; }
.small-muted { color: #637780; font-size: .88rem; }
.family-card {
    border: 1px solid #dce5e8; border-radius: 12px; padding: .8rem 1rem;
    margin-bottom: .55rem; background: #fff;
}
.notice {
    background: #fff8e8; border-right: 4px solid #d99b26; padding: .9rem 1rem;
    border-radius: 8px; line-height: 1.9;
}
</style>
""", unsafe_allow_html=True)

FAMILIES = [
    {"id": 1, "name": "خانواده ۱", "members": 4, "need": 5, "detail": "درآمد خانواده قطع شده و ذخیره غذایی آن‌ها تقریباً تمام شده است.", "urgent": True},
    {"id": 2, "name": "خانواده ۲", "members": 3, "need": 3, "detail": "درآمد کم و ناپایدار دارند؛ برای تأمین مایحتاج این هفته مشکل دارند.", "urgent": False},
    {"id": 3, "name": "خانواده ۳", "members": 5, "need": 4, "detail": "یکی از اعضای خانواده نیازمند داروی ضروری و هزینه درمان است.", "urgent": True},
    {"id": 4, "name": "خانواده ۴", "members": 2, "need": 2, "detail": "درآمد محدود دارند، اما برای چند روز ذخیره غذایی دارند.", "urgent": False},
    {"id": 5, "name": "خانواده ۵", "members": 6, "need": 5, "detail": "خانواده پرجمعیت است و سرپرست آن اخیراً شغلش را از دست داده است.", "urgent": True},
    {"id": 6, "name": "خانواده ۶", "members": 3, "need": 4, "detail": "هزینه غیرمنتظره مسکن بخش زیادی از درآمدشان را مصرف کرده است.", "urgent": False},
    {"id": 7, "name": "خانواده ۷", "members": 4, "need": 3, "detail": "درآمد ثابت اما ناکافی دارند و برای خرید مواد غذایی دچار کمبودند.", "urgent": False},
    {"id": 8, "name": "خانواده ۸", "members": 2, "need": 4, "detail": "یکی از اعضا بیمار است و خانواده توان تأمین هم‌زمان دارو و غذا را ندارد.", "urgent": True},
]

def get_ai_config():
    return {
        "key": st.session_state.get("api_key", os.getenv("OPENAI_API_KEY", "")),
        "base": st.session_state.get("base_url", os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")).rstrip("/"),
        "model": st.session_state.get("model", os.getenv("OPENAI_MODEL", "gpt-4o-mini")),
    }

def call_ai(user_text: str):
    cfg = get_ai_config()
    if not cfg["key"]:
        return None, "کلید API تنظیم نشده است. می‌توانی تصمیم را دستی انتخاب کنی؛ در این حالت تحلیل AI اجرا نمی‌شود."
    system = """تو دستیار تحلیل تصمیم در یک شبیه‌ساز آموزشی هستی. قاضی اخلاقی نیستی و نباید بگویی کاربر عادل یا ناعادل است.
از متن کاربر فقط شناسه خانواده‌هایی را که قصد تخصیص بسته به آن‌ها دارد استخراج کن.
قواعد: شناسه‌ها فقط عددهای 1 تا 8؛ حداکثر 6 خانواده؛ شناسه تکراری حذف شود؛ اگر متن مبهم است، آن را در clarification بنویس.
خروجی فقط JSON معتبر با این ساختار باشد:
{"selected_ids":[1,2],"reason_summary":"خلاصه کوتاه استدلال کاربر","assumptions":["فرض‌های قابل تشخیص"],"clarification":"سؤال تکمیلی یا رشته خالی"}
هیچ خانواده‌ای را خودسرانه اضافه نکن. اگر تصمیم قابل استخراج نیست selected_ids را خالی برگردان."""
    payload = {
        "model": cfg["model"],
        "temperature": 0.1,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user_text}
        ]
    }
    try:
        response = requests.post(
            cfg["base"] + "/chat/completions",
            headers={"Authorization": f"Bearer {cfg['key']}", "Content-Type": "application/json"},
            json=payload, timeout=35
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        data = json.loads(content)
        ids = []
        for x in data.get("selected_ids", []):
            try:
                n = int(x)
                if 1 <= n <= 8 and n not in ids:
                    ids.append(n)
            except (ValueError, TypeError):
                pass
        data["selected_ids"] = ids[:6]
        return data, None
    except Exception as e:
        return None, f"ارتباط با سرویس AI ناموفق بود: {e}"

def calculate(ids, phase):
    selected = set(ids)
    served = [f for f in FAMILIES if f["id"] in selected]
    urgent_served = sum(1 for f in served if f["urgent"])
    need_points = sum(f["need"] for f in served)
    total_urgent = sum(1 for f in FAMILIES if f["urgent"])
    uncovered_urgent = total_urgent - urgent_served
    # The revealed information changes the scenario assumptions, not the original facts.
    if phase == 2:
        # New verified information: family 2 has received a one-time food package elsewhere.
        # Family 4 has an unexpected medicine cost this week.
        adjusted = []
        for f in FAMILIES:
            g = dict(f)
            if g["id"] == 2:
                g["need"] = 1
                g["urgent"] = False
            if g["id"] == 4:
                g["need"] = 4
                g["urgent"] = True
            adjusted.append(g)
        served2 = [f for f in adjusted if f["id"] in selected]
        urgent_served = sum(1 for f in served2 if f["urgent"])
        need_points = sum(f["need"] for f in served2)
        total_urgent = sum(1 for f in adjusted if f["urgent"])
        uncovered_urgent = total_urgent - urgent_served
    return {
        "count": len(served),
        "urgent_served": urgent_served,
        "urgent_total": total_urgent,
        "need_points": need_points,
        "uncovered_urgent": uncovered_urgent,
        "served_names": [f["name"] for f in served],
    }

if "selected_ids" not in st.session_state:
    st.session_state.selected_ids = []
if "phase" not in st.session_state:
    st.session_state.phase = 1
if "decision_text" not in st.session_state:
    st.session_state.decision_text = ""
if "analysis" not in st.session_state:
    st.session_state.analysis = None
if "confirmed" not in st.session_state:
    st.session_state.confirmed = False

st.markdown("""
<div class="hero">
  <h1>⚖️ ردپای عدالت</h1>
  <p>یک تجربه تعاملی برای دیدن پیامد تصمیم‌های اجتماعی؛ تصمیم بگیر، استدلالت را بررسی کن و با اطلاعات تازه دوباره فکر کن.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("تنظیمات")
    st.caption("اتصال اختیاری به یک API سازگار با OpenAI")
    st.text_input("آدرس پایه API", value=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"), key="base_url")
    st.text_input("نام مدل", value=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), key="model")
    st.text_input("کلید API", type="password", value=os.getenv("OPENAI_API_KEY", ""), key="api_key")
    st.caption("کلید فقط در نشست فعلی برنامه استفاده می‌شود و در فایل پروژه ذخیره نمی‌شود.")
    st.divider()
    st.markdown("**راهنمای نسخه آزمایشی**")
    st.caption("بدون کلید API هم می‌توانی سناریو را با انتخاب دستی اجرا کنی. در این حالت قابلیت تحلیل زبانی AI غیرفعال است.")
    if st.button("شروع دوباره سناریو", use_container_width=True):
        for k in ["selected_ids", "phase", "decision_text", "analysis", "confirmed"]:
            if k in st.session_state:
                del st.session_state[k]
        st.rerun()

st.subheader("مرحله ۱: مسئله را بشناس")
st.markdown("""
<div class="notice">
<strong>سناریوی فرضی:</strong> یک گروه امدادرسانی فقط ۶ بسته کمک در اختیار دارد، اما ۸ خانواده درخواست کمک داده‌اند.
اطلاعات زیر تمام چیزی نیست که باید درباره زندگی این خانواده‌ها بدانیم؛ فقط داده‌های اولیه این سناریو است.
</div>
""", unsafe_allow_html=True)

cols = st.columns(4)
for i, f in enumerate(FAMILIES):
    with cols[i % 4]:
        urgency = "نیاز فوری" if f["urgent"] else "نیاز غیرفوری در اطلاعات فعلی"
        st.markdown(f"""
        <div class="family-card">
          <strong>{f['name']}</strong><br>
          <span class="small-muted">{f['members']} نفر</span><br>
          <span>{f['detail']}</span><br>
          <span class="small-muted">{urgency}</span>
        </div>
        """, unsafe_allow_html=True)

st.divider()
st.subheader("مرحله ۲: تصمیم خودت را توضیح بده")
st.write("به زبان خودت بنویس بسته‌ها را به کدام خانواده‌ها می‌دهی و چرا. لازم نیست از اصطلاحات تخصصی استفاده کنی.")
st.text_area(
    "استدلال و تصمیم تو",
    key="decision_text",
    height=120,
    placeholder="مثلاً بسته‌ها را به خانواده‌های ۱، ۳، ۵، ۶، ۷ و ۸ می‌دهم؛ چون ابتداویت را به فوریت نیاز و تعداد اعضای خانواده می‌دهم..."
)

col_a, col_b = st.columns([1, 1])
with col_a:
    if st.button("تحلیل متن با AI", type="primary", use_container_width=True):
        if not st.session_state.decision_text.strip():
            st.warning("اول تصمیم و استدلالت را بنویس.")
        else:
            with st.spinner("در حال تحلیل متن..."):
                result, error = call_ai(st.session_state.decision_text)
            if error:
                st.error(error)
            else:
                st.session_state.analysis = result
                st.session_state.selected_ids = result["selected_ids"]
                st.session_state.confirmed = False
                st.rerun()
with col_b:
    if st.button("انتخاب دستی خانواده‌ها", use_container_width=True):
        st.session_state.analysis = None
        st.session_state.confirmed = False
        st.info("انتخاب خانواده‌ها را در بخش بعد انجام بده.")

if st.session_state.analysis:
    a = st.session_state.analysis
    st.markdown("#### برداشت AI از تصمیم تو")
    st.write(a.get("reason_summary", "خلاصه‌ای استخراج نشد."))
    if a.get("assumptions"):
        st.write("**فرض‌هایی که AI از متن برداشت کرده:**")
        for item in a["assumptions"]:
            st.write(f"- {item}")
    if a.get("clarification"):
        st.warning("سؤال تکمیلی: " + a["clarification"])
    st.caption("این برداشت فقط پیشنهاد استخراج‌شده از متن است؛ قبل از محاسبه باید خودت آن را تأیید کنی.")

st.divider()
st.subheader("مرحله ۳: تصمیم را تأیید یا اصلاح کن")
st.caption("حداکثر ۶ خانواده را انتخاب کن. انتخاب نهایی با توست، نه با هوش مصنوعی.")
selected = []
check_cols = st.columns(4)
for i, f in enumerate(FAMILIES):
    with check_cols[i % 4]:
        default = f["id"] in st.session_state.selected_ids
        if st.checkbox(f"{f['name']} را انتخاب می‌کنم", value=default, key=f"fam_{f['id']}"):
            selected.append(f["id"])

st.session_state.selected_ids = selected
st.write(f"تعداد انتخاب‌شده: **{len(selected)} از ۶**")
if len(selected) > 6:
    st.error("بیشتر از ۶ خانواده انتخاب کرده‌ای. باید انتخابت را اصلاح کنی.")
elif len(selected) == 6:
    st.success("تعداد انتخاب‌ها معتبر است.")
else:
    st.info("برای ادامه دقیقاً ۶ خانواده انتخاب کن.")

if st.button("تأیید تصمیم و مشاهده پیامدها", disabled=(len(selected) != 6), use_container_width=True):
    st.session_state.confirmed = True
    st.session_state.phase = 1
    st.rerun()

if st.session_state.confirmed:
    st.divider()
    st.subheader("مرحله ۴: پیامد تصمیم تو")
    result = calculate(st.session_state.selected_ids, st.session_state.phase)
    m1, m2, m3 = st.columns(3)
    with m1:
        st.markdown(f'<div class="metric-card"><div>خانواده‌های دریافت‌کننده</div><div class="metric-number">{result["count"]} از ۸</div></div>', unsafe_allow_html=True)
    with m2:
        st.markdown(f'<div class="metric-card"><div>خانواده‌های دارای نیاز فوری که کمک گرفتند</div><div class="metric-number">{result["urgent_served"]} از {result["urgent_total"]}</div></div>', unsafe_allow_html=True)
    with m3:
        st.markdown(f'<div class="metric-card"><div>امتیاز نیاز پوشش‌داده‌شده در مدل سناریو</div><div class="metric-number">{result["need_points"]}</div></div>', unsafe_allow_html=True)
    st.write("**خانواده‌های انتخاب‌شده:** " + "، ".join(result["served_names"]))
    st.markdown("""
    <div class="notice">
    این اعداد فقط پیامد تصمیم را بر اساس داده‌ها و فرض‌های همین سناریو نشان می‌دهند.
    آن‌ها «نمره عدالت» نیستند و به‌تنهایی ثابت نمی‌کنند تصمیمی عادلانه یا ناعادلانه بوده است.
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.phase == 1:
        st.divider()
        st.subheader("مرحله ۵: اطلاعات تازه")
        st.write("پس از بررسی دوباره، دو خبر معتبر به دست گروه امدادرسانی رسیده است:")
        st.info("۱) خانواده ۲ از یک نهاد دیگر کمک غذایی یک‌باره دریافت کرده است؛ بنابراین فوریت نیاز غذایی آن‌ها در این هفته کمتر شده است.")
        st.info("۲) خانواده ۴ با یک هزینه غیرمنتظره دارو روبه‌رو شده و نیاز فوری آن‌ها افزایش یافته است.")
        st.write("این اطلاعات تازه لزوماً تصمیم قبلی تو را باطل نمی‌کند؛ اما ممکن است دلایل تو را تغییر دهد.")
        if st.button("اطلاعات جدید را وارد تصمیم کن", type="primary", use_container_width=True):
            st.session_state.phase = 2
            st.rerun()
    else:
        st.subheader("بازنگری پس از اطلاعات تازه")
        revised = calculate(st.session_state.selected_ids, 2)
        st.write(f"با انتخاب فعلی، {revised['urgent_served']} مورد از {revised['urgent_total']} نیاز فوری پوشش داده می‌شود.")
        st.write("حالا می‌توانی انتخاب خانواده‌ها را در مرحله ۳ تغییر بدهی و دوباره پیامدها را محاسبه کنی.")
        if st.button("بازگشت و اصلاح تصمیم", use_container_width=True):
            st.session_state.confirmed = False
            st.rerun()

st.divider()
with st.expander("درباره منطق این نسخه و محدودیت‌های آن"):
    st.write("""
    - خانواده‌ها و اطلاعات این سناریو ساختگی‌اند.
    - فوریت و امتیاز نیاز، فرض‌های طراحی‌شده برای یک تمرین آموزشی‌اند؛ معیار علمی یا شرعی جامع عدالت نیستند.
    - AI فقط متن را به انتخاب‌های ساختاریافته تبدیل می‌کند و خلاصه‌ای از استدلال می‌دهد.
    - محاسبات پیامدها با کد ثابت انجام می‌شود.
    - این نسخه هنوز منبع دینی مستند یا داوری فقهی ارائه نمی‌کند؛ افزودن محتوای دینی باید پس از انتخاب منابع معتبر و بررسی انسانی انجام شود.
    """)
st.caption("نسخه آزمایشی ۰.۱ | ردپای عدالت")
