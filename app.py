import streamlit as st
import random
from collections import defaultdict
from itertools import combinations

st.set_page_config(page_title="탁구 복식 대진표 생성기", page_icon="🏓", layout="centered")

# 깔끔한 스타일 입히기
st.markdown("""
    <style>
    .main .block-container { padding-top: 2rem; }
    h1 { color: #1E88E5; text-align: center; font-size: 24px !important; }
    .stButton>button { width: 100%; border-radius: 10px; font-weight: bold; }
    </style>
    """, unsafe_import_encoded=True)

st.title("🏓 탁구 복식 대진표 생성기")
st.write("청팀과 백팀의 인원과 이름을 입력하면 중복을 최소화한 복식 대진표를 짜 드립니다.")

# 1. 설정 입력
st.subheader("⚙️ 기본 경기 설정")
col_count1, col_count2, col_count3 = st.columns(3)
with col_count1:
    blue_count = st.number_input("🔵 청팀 인원수", min_value=2, value=4, step=1)
with col_count2:
    white_count = st.number_input("⚪ 백팀 인원수", min_value=2, value=4, step=1)
with col_count3:
    min_games = st.number_input("🔥 최소 경기수", min_value=1, value=2, step=1)

# 2. 이름 입력 받기
st.subheader("📝 참가자 이름 입력")
col1, col2 = st.columns(2)

with col1:
    st.markdown("**🔵 청팀 명단**")
    blue_team = []
    for i in range(blue_count):
        name = st.text_input(f"청팀 선수 {i+1}", value=f"청팀{i+1}", key=f"blue_{i}")
        blue_team.append(name.strip())

with col2:
    st.markdown("**⚪ 백팀 명단**")
    white_team = []
    for i in range(white_count):
        name = st.text_input(f"백팀 선수 {i+1}", value=f"백팀{i+1}", key=f"white_{i}")
        white_team.append(name.strip())

# 3. 대진표 생성 버튼
if st.button("🚀 대진표 자동 생성하기", type="primary"):
    player_counts = defaultdict(int)
    used_pairs = set()
    used_matches = set()

    blue_pairs = list(combinations(blue_team, 2))
    white_pairs = list(combinations(white_team, 2))

    matches = []
    round_num = 1
    max_attempts = 3000

    while any(player_counts[p] < min_games for p in blue_team + white_team) and max_attempts > 0:
        max_attempts -= 1
        random.shuffle(blue_pairs)
        random.shuffle(white_pairs)
        
        def pair_score(pair):
            return sum(player_counts[p] for p in pair) + (5 if pair in used_pairs else 0)

        blue_pairs.sort(key=pair_score)
        white_pairs.sort(key=pair_score)

        selected_match = None
        for b_pair in blue_pairs:
            for w_pair in white_pairs:
                match_id = (tuple(sorted(b_pair)), tuple(sorted(w_pair)))
                if match_id not in used_matches:
                    selected_match = (b_pair, w_pair)
                    break
            if selected_match:
                break

        if not selected_match:
            selected_match = (blue_pairs[0], white_pairs[0])

        b_pair, w_pair = selected_match
        matches.append((round_num, b_pair, w_pair))
        used_pairs.add(tuple(sorted(b_pair)))
        used_pairs.add(tuple(sorted(w_pair)))
        used_matches.add((tuple(sorted(b_pair)), tuple(sorted(w_pair))))
        
        for p in b_pair + w_pair:
            player_counts[p] += 1
        round_num += 1

    # 결과 출력
    st.success(f"🎯 총 {len(matches)}개의 대진이 생성되었습니다!")
    
    st.subheader("📅 추천 경기 일정")
    for r, blue, white in matches:
        st.info(f"**[{r}경기]** 🔵 ({blue[0]}, {blue[1]})  **VS** ⚪ ({white[0]}, {white[1]})")
        
    st.subheader("📊 선수별 최종 출전 횟수")
    col_res1, col_res2 = st.columns(2)
    with col_res1:
        st.markdown("**🔵 청팀 출전 정보**")
        for p in blue_team:
            st.write(f"• {p}: {player_counts[p]}회")
    with col_res2:
        st.markdown("**⚪ 백팀 출전 정보**")
        for p in white_team:
            st.write(f"• {p}: {player_counts[p]}회")
