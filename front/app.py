import streamlit as st
import requests
import time

BACKEND_URL = "http://backend:8000"

st.set_page_config(page_title="오늘 뭐 입지? 🎰", page_icon="🎰", layout="centered")

# 스타일
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;700;900&display=swap');

html, body, [class*="css"] {
    font-family: 'Noto Sans KR', sans-serif;
}

.title-area {
    text-align: center;
    padding: 2rem 0 1rem;
}
.title-area h1 {
    font-size: 2.4rem;
    font-weight: 900;
    letter-spacing: -1px;
    margin-bottom: 0.2rem;
}
.title-area p {
    color: #888;
    font-size: 0.95rem;
}

/* 슬롯 박스 */
.slot-wrapper {
    display: flex;
    justify-content: center;
    gap: 16px;
    margin: 1.5rem 0;
}
.slot-box {
    background: #1a1a1a;
    border: 2px solid #333;
    border-radius: 16px;
    width: 160px;
    padding: 1rem 0.5rem;
    text-align: center;
}
.slot-label {
    color: #aaa;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 0.6rem;
}
.slot-value {
    color: #fff;
    font-size: 1.05rem;
    font-weight: 700;
    min-height: 2.5rem;
    display: flex;
    align-items: center;
    justify-content: center;
    line-height: 1.3;
}
.slot-value.spinning {
    color: #f5c518;
    animation: flicker 0.1s infinite;
}
@keyframes flicker {
    0%   { opacity: 1; }
    50%  { opacity: 0.3; }
    100% { opacity: 1; }
}

/* 결과 카드 */
.result-card {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
    border: 1px solid #e94560;
    border-radius: 20px;
    padding: 1.8rem;
    text-align: center;
    margin: 1rem 0;
}
.result-label {
    color: #e94560;
    font-size: 0.8rem;
    font-weight: 700;
    letter-spacing: 3px;
    margin-bottom: 0.5rem;
}
.result-title {
    color: #fff;
    font-size: 1.6rem;
    font-weight: 900;
    margin-bottom: 1rem;
}
.result-comment {
    color: #ccc;
    font-size: 0.95rem;
    line-height: 1.6;
    background: rgba(255,255,255,0.05);
    border-radius: 10px;
    padding: 0.8rem 1rem;
}

.tag-row {
    display: flex;
    justify-content: center;
    gap: 8px;
    flex-wrap: wrap;
    margin: 0.8rem 0;
}
.tag {
    background: rgba(229, 69, 96, 0.15);
    border: 1px solid #e94560;
    color: #e94560;
    border-radius: 20px;
    padding: 4px 14px;
    font-size: 0.8rem;
    font-weight: 700;
}
</style>
""", unsafe_allow_html=True)

# 헤더
st.markdown("""
<div class="title-area">
    <h1>🎰 오늘 뭐 입지?</h1>
    <p>날씨 · 일정 · 무드를 고르면 슬롯이 코디를 골라드려요</p>
</div>
""", unsafe_allow_html=True)

st.divider()

# 입력값
col1, col2, col3 = st.columns(3)
with col1:
    weather = st.selectbox("☁️ 오늘 날씨", ["맑음", "흐림", "비", "눈", "더움", "추움"])
with col2:
    schedule = st.selectbox("📅 오늘 일정", ["학교 수업", "카페 공부", "약속·데이트", "집에서 쉬는 날"])
with col3:
    mood = st.selectbox("✨ 오늘 무드", ["깔끔하게", "편하게", "힙하게", "아무래도 좋아"])

st.divider()

# 슬롯머신
slot_placeholder = st.empty()

def render_slots(top="?", bottom="?", shoes="?", spinning=False):
    spin_class = "spinning" if spinning else ""
    slot_placeholder.markdown(f"""
    <div class="slot-wrapper">
        <div class="slot-box">
            <div class="slot-label">👕 상의</div>
            <div class="slot-value {spin_class}">{top}</div>
        </div>
        <div class="slot-box">
            <div class="slot-label">👖 하의</div>
            <div class="slot-value {spin_class}">{bottom}</div>
        </div>
        <div class="slot-box">
            <div class="slot-label">👟 신발</div>
            <div class="slot-value {spin_class}">{shoes}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# 초기 슬롯 표시
if "result" not in st.session_state:
    render_slots()

# 이전 결과 슬롯 표시
if "result" in st.session_state:
    r = st.session_state.result
    render_slots(r["top"], r["bottom"], r["shoes"])

# 슬롯 돌리기! 버튼
_, btn_mid, _ = st.columns([1, 2, 1])
with btn_mid:
    btn_label = "🔄 다시 돌리기" if "result" in st.session_state else "🎰 슬롯 돌리기!"
    spin_btn = st.button(btn_label, use_container_width=True, type="primary")
retry_btn = False

# 슬롯 애니메이션
SPIN_ITEMS = {
    "top":    ["셔츠", "티셔츠", "니트", "후드티", "블라우스", "맨투맨", "자켓", "코트"],
    "bottom": ["데님", "슬랙스", "스커트", "조거팬츠", "와이드팬츠", "반바지", "레깅스"],
    "shoes":  ["스니커즈", "로퍼", "부츠", "샌들", "슬립온", "워커", "뮬", "플랫폼"],
}

import random

def run_slot_animation(final_top, final_bottom, final_shoes):
    """슬롯머신 애니메이션: 랜덤 아이템이 빠르게 바뀌다가 순서대로 멈춤"""
    total_frames = 18

    for frame in range(total_frames):
        # 각 슬롯 멈추는 타이밍
        t = final_top    if frame >= 8  else random.choice(SPIN_ITEMS["top"])
        b = final_bottom if frame >= 13 else random.choice(SPIN_ITEMS["bottom"])
        s = final_shoes  if frame >= 17 else random.choice(SPIN_ITEMS["shoes"])

        still_spinning = frame < 17
        render_slots(t, b, s, spinning=still_spinning)
        time.sleep(0.12)

    # 최종값
    render_slots(final_top, final_bottom, final_shoes, spinning=False)

# 추천 요청
def fetch_and_animate(weather, schedule, mood):
    try:
        res = requests.post(
            f"{BACKEND_URL}/recommend",
            json={"weather": weather, "schedule": schedule, "mood": mood}
        )
        data = res.json()
        run_slot_animation(data["top"], data["bottom"], data["shoes"])
        st.session_state.result = data
        st.rerun()
    except Exception as e:
        st.error(f"서버 연결 실패: {e}")

if spin_btn or retry_btn:
    fetch_and_animate(weather, schedule, mood)

# 결과 카드
if "result" in st.session_state:
    r = st.session_state.result
    st.markdown(f"""
    <div class="result-card">
        <div class="result-label">TODAY'S OUTFIT</div>
        <div class="result-title">{r['label']}</div>
        <div class="tag-row">
            <span class="tag">{r['weather']}</span>
            <span class="tag">{r['schedule']}</span>
            <span class="tag">{r['mood']}</span>
        </div>
        <div class="result-comment">💬 {r['comment']}</div>
    </div>
    """, unsafe_allow_html=True)