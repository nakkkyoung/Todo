import streamlit as st
import json
import os
from datetime import datetime

DATA_FILE = "todos.json"
CATEGORIES = ["업무", "개인", "공부"]
CAT_COLORS = {"업무": "#2196F3", "개인": "#9C27B0", "공부": "#FF9800"}
CAT_BG = {"업무": "#E3F2FD", "개인": "#F3E5F5", "공부": "#FFF3E0"}

# ── 키워드 사전 ─────────────────────────────────────
KEYWORDS = {
    "업무": [
        "회의", "미팅", "meeting", "보고서", "보고", "기획", "기획서",
        "발표", "프레젠테이션", "ppt", "이메일", "메일", "mail",
        "제안서", "계약", "클라이언트", "고객", "프로젝트", "project",
        "출장", "slack", "슬랙", "팀", "마감", "데드라인", "deadline",
        "검토", "승인", "결재", "인사", "채용", "면접", "업무",
        "기획안", "견적", "세금", "급여", "월급", "회사", "사무",
        "협의", "협력", "파트너", "거래처", "납기", "일정",
    ],
    "개인": [
        "운동", "헬스", "gym", "조깅", "러닝", "수영", "요가",
        "청소", "빨래", "설거지", "집안일", "장보기", "쇼핑",
        "요리", "밥", "저녁", "점심", "아침", "식사",
        "병원", "의원", "약국", "진료", "검진", "건강",
        "약속", "만남", "친구", "가족", "부모", "형제", "자매",
        "여행", "휴가", "나들이", "데이트", "취미", "독서 취미",
        "산책", "반려동물", "강아지", "고양이", "개인", "생일",
        "결혼", "이사", "집", "렌트", "보험", "은행", "통장",
    ],
    "공부": [
        "공부", "학습", "스터디", "study",
        "강의", "인강", "온라인강의", "유튜브강의",
        "책", "독서", "읽기", "교재", "textbook",
        "시험", "수능", "토익", "토플", "ielts", "toeic",
        "자격증", "certificate", "자격", "면허",
        "과제", "숙제", "레포트", "리포트", "논문",
        "복습", "예습", "노트", "정리", "암기", "외우기",
        "수업", "강좌", "클래스", "class", "course",
        "프로그래밍", "코딩", "코드", "개발", "python", "파이썬",
        "수학", "영어", "한국어", "일본어", "중국어", "language",
        "알고리즘", "데이터", "분석", "머신러닝", "ai",
    ],
}


# ── 자동 분류 함수 ───────────────────────────────────
def classify(text: str) -> tuple[str | None, list[str]]:
    """
    텍스트에서 키워드 매칭 후 (추천 카테고리, 매칭된 키워드 목록) 반환.
    매칭 없으면 (None, []).
    """
    text_lower = text.lower()
    scores: dict[str, list[str]] = {"업무": [], "개인": [], "공부": []}

    for cat, kws in KEYWORDS.items():
        for kw in kws:
            if kw in text_lower:
                scores[cat].append(kw)

    best = max(scores, key=lambda c: len(scores[c]))
    if not scores[best]:
        return None, []
    return best, scores[best]


# ── 데이터 로드 / 저장 ──────────────────────────────
def load_todos():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return []


def save_todos(todos):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(todos, f, ensure_ascii=False, indent=2)


# ── 세션 초기화 ─────────────────────────────────────
if "todos" not in st.session_state:
    st.session_state.todos = load_todos()
if "edit_id" not in st.session_state:
    st.session_state.edit_id = None
if "show_form" not in st.session_state:
    st.session_state.show_form = False
if "form_text" not in st.session_state:
    st.session_state.form_text = ""
if "form_category" not in st.session_state:
    st.session_state.form_category = "업무"
if "auto_classified" not in st.session_state:
    st.session_state.auto_classified = False


# ── 진행률 계산 ─────────────────────────────────────
def calc_progress(todos, category=None):
    items = todos if category is None else [t for t in todos if t["category"] == category]
    total = len(items)
    done = sum(1 for t in items if t["completed"])
    pct = int(done / total * 100) if total > 0 else 0
    return pct, done, total


# ── 페이지 설정 ─────────────────────────────────────
st.set_page_config(page_title="할 일 관리", page_icon="📋", layout="centered")

st.markdown("""
<style>
  .block-container { max-width: 680px; padding-top: 2rem; }
  .cat-badge {
    font-size: 11px; font-weight: 700; padding: 2px 9px;
    border-radius: 12px; display: inline-block;
  }
  .auto-badge {
    font-size: 11px; font-weight: 700; padding: 2px 8px;
    border-radius: 10px; background: #E8F5E9; color: #2E7D32;
    display: inline-block; margin-left: 4px;
  }
  .kw-chip {
    display: inline-block; font-size: 11px;
    background: #F5F5F5; color: #555;
    border-radius: 8px; padding: 1px 7px; margin: 2px 2px 0 0;
  }
  .done-text { text-decoration: line-through; color: #bbb; }
  .progress-label { font-size: 13px; font-weight: 600; color: #4CAF50; margin-bottom: 4px; }
</style>
""", unsafe_allow_html=True)


# ── 헤더 ────────────────────────────────────────────
st.markdown("## 📋 할 일 관리")

pct, done, total = calc_progress(st.session_state.todos)
st.markdown(f'<div class="progress-label">{pct}% 완료 · {done}/{total}개</div>', unsafe_allow_html=True)
st.progress(pct / 100)

st.divider()


# ── 카테고리 탭 ─────────────────────────────────────
tab_labels = ["전체"] + CATEGORIES
tabs = st.tabs(tab_labels)

for tab_idx, (tab, label) in enumerate(zip(tabs, tab_labels)):
    with tab:
        filtered = (
            st.session_state.todos
            if label == "전체"
            else [t for t in st.session_state.todos if t["category"] == label]
        )

        if not filtered:
            st.markdown(
                '<p style="color:#ccc;text-align:center;padding:32px 0">할 일이 없습니다 🎉</p>',
                unsafe_allow_html=True,
            )
        else:
            for todo in filtered:
                col_check, col_text, col_cat, col_edit, col_del = st.columns([0.5, 5, 1.4, 0.6, 0.6])

                with col_check:
                    checked = st.checkbox(
                        "", value=todo["completed"],
                        key=f"check_{todo['id']}_{tab_idx}"
                    )
                    if checked != todo["completed"]:
                        todo["completed"] = checked
                        save_todos(st.session_state.todos)
                        st.rerun()

                with col_text:
                    text_style = "done-text" if todo["completed"] else ""
                    auto_tag = ""
                    if todo.get("auto_classified"):
                        auto_tag = '<span class="auto-badge">✨ 자동분류</span>'
                    st.markdown(
                        f'<span class="{text_style}" style="font-size:15px">{todo["text"]}</span>{auto_tag}',
                        unsafe_allow_html=True,
                    )

                with col_cat:
                    color = CAT_COLORS[todo["category"]]
                    bg = CAT_BG[todo["category"]]
                    st.markdown(
                        f'<span class="cat-badge" style="background:{bg};color:{color}">{todo["category"]}</span>',
                        unsafe_allow_html=True,
                    )

                with col_edit:
                    if st.button("✏️", key=f"edit_{todo['id']}_{tab_idx}", help="수정"):
                        st.session_state.edit_id = todo["id"]
                        st.session_state.form_text = todo["text"]
                        st.session_state.form_category = todo["category"]
                        st.session_state.auto_classified = False
                        st.session_state.show_form = True
                        st.rerun()

                with col_del:
                    if st.button("🗑️", key=f"del_{todo['id']}_{tab_idx}", help="삭제"):
                        st.session_state.todos = [
                            t for t in st.session_state.todos if t["id"] != todo["id"]
                        ]
                        save_todos(st.session_state.todos)
                        st.rerun()

st.divider()


# ── 카테고리별 진행률 ───────────────────────────────
st.markdown("**카테고리별 진행률**")
col1, col2, col3 = st.columns(3)
for col, cat in zip([col1, col2, col3], CATEGORIES):
    with col:
        p, d, t = calc_progress(st.session_state.todos, cat)
        color = CAT_COLORS[cat]
        st.markdown(f'<span style="font-size:13px;font-weight:700;color:{color}">{cat}</span>', unsafe_allow_html=True)
        st.progress(p / 100)
        st.markdown(f'<span style="font-size:12px;color:#888">{d}/{t}개 · {p}%</span>', unsafe_allow_html=True)

st.divider()


# ── 추가 / 수정 폼 ──────────────────────────────────
editing_todo = None
if st.session_state.edit_id is not None:
    editing_todo = next(
        (t for t in st.session_state.todos if t["id"] == st.session_state.edit_id), None
    )

if st.session_state.show_form or editing_todo:
    form_title = "✏️ 할 일 수정" if editing_todo else "➕ 할 일 추가"

    with st.container(border=True):
        st.markdown(f"**{form_title}**")

        # 텍스트 입력 (실시간 자동 분류)
        input_text = st.text_input(
            "할 일 내용",
            value=st.session_state.form_text,
            placeholder="예: 팀 회의 자료 준비, 영어 단어 외우기, 병원 예약",
            max_chars=100,
            key="live_input",
        )

        # 입력값 변경 시 자동 분류 실행
        if input_text != st.session_state.form_text:
            st.session_state.form_text = input_text
            suggested, matched_kws = classify(input_text)
            if suggested:
                st.session_state.form_category = suggested
                st.session_state.auto_classified = True
                st.session_state._matched_kws = matched_kws
            else:
                st.session_state.auto_classified = False
                st.session_state._matched_kws = []

        # 자동 분류 결과 표시
        if st.session_state.auto_classified and st.session_state.form_text:
            matched_kws = getattr(st.session_state, "_matched_kws", [])
            kw_chips = "".join(f'<span class="kw-chip">{k}</span>' for k in matched_kws[:5])
            cat = st.session_state.form_category
            color = CAT_COLORS[cat]
            bg = CAT_BG[cat]
            st.markdown(
                f'✨ <strong style="color:{color}">"{cat}"</strong>으로 자동 분류됐어요 &nbsp;'
                f'<span class="cat-badge" style="background:{bg};color:{color}">{cat}</span><br>'
                f'<span style="font-size:12px;color:#999">감지된 키워드: {kw_chips}</span>',
                unsafe_allow_html=True,
            )

        # 카테고리 선택 (자동 분류 결과 반영, 수동 변경도 가능)
        cat_index = CATEGORIES.index(st.session_state.form_category)
        category = st.radio(
            "카테고리 (자동 분류 결과를 직접 바꿀 수 있어요)",
            CATEGORIES,
            index=cat_index,
            horizontal=True,
            key="cat_radio",
        )

        # 라디오를 수동으로 바꾸면 자동분류 플래그 해제
        if category != st.session_state.form_category:
            st.session_state.form_category = category
            st.session_state.auto_classified = False

        col_cancel, col_save = st.columns([1, 2])
        with col_cancel:
            if st.button("취소", use_container_width=True):
                st.session_state.show_form = False
                st.session_state.edit_id = None
                st.session_state.form_text = ""
                st.session_state.form_category = "업무"
                st.session_state.auto_classified = False
                st.rerun()

        with col_save:
            if st.button("저장", type="primary", use_container_width=True):
                text = st.session_state.form_text.strip()
                if not text:
                    st.warning("할 일 내용을 입력하세요.")
                else:
                    final_cat = st.session_state.form_category
                    auto_flag = st.session_state.auto_classified

                    if editing_todo:
                        for t in st.session_state.todos:
                            if t["id"] == editing_todo["id"]:
                                t["text"] = text
                                t["category"] = final_cat
                                t["auto_classified"] = auto_flag
                    else:
                        st.session_state.todos.append({
                            "id": int(datetime.now().timestamp() * 1000),
                            "text": text,
                            "category": final_cat,
                            "completed": False,
                            "auto_classified": auto_flag,
                            "createdAt": datetime.now().isoformat(),
                        })

                    save_todos(st.session_state.todos)
                    st.session_state.show_form = False
                    st.session_state.edit_id = None
                    st.session_state.form_text = ""
                    st.session_state.form_category = "업무"
                    st.session_state.auto_classified = False
                    st.rerun()

if not st.session_state.show_form and st.session_state.edit_id is None:
    if st.button("＋ 할 일 추가", type="primary", use_container_width=True):
        st.session_state.show_form = True
        st.session_state.form_text = ""
        st.session_state.form_category = "업무"
        st.session_state.auto_classified = False
        st.rerun()
