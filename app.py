import streamlit as st
import json
import os
from datetime import datetime

DATA_FILE = "todos.json"
CATEGORIES = ["업무", "개인", "공부"]
CAT_COLORS = {"업무": "#2196F3", "개인": "#9C27B0", "공부": "#FF9800"}
CAT_BG = {"업무": "#E3F2FD", "개인": "#F3E5F5", "공부": "#FFF3E0"}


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
    .todo-card {
        display: flex; align-items: center; gap: 10px;
        padding: 10px 14px; border-radius: 10px;
        background: #fff; border: 1px solid #f0f0f0;
        margin-bottom: 6px;
    }
    .cat-badge {
        font-size: 11px; font-weight: 700; padding: 2px 9px;
        border-radius: 12px; display: inline-block;
    }
    .done-text { text-decoration: line-through; color: #bbb; }
    .progress-label { font-size: 13px; font-weight: 600; color: #4CAF50; margin-bottom: 4px; }
    div[data-testid="stProgress"] > div > div { background: #4CAF50 !important; }
    .stButton > button { border-radius: 10px; }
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
            st.markdown('<p style="color:#ccc;text-align:center;padding:32px 0">할 일이 없습니다 🎉</p>', unsafe_allow_html=True)
        else:
            for todo in filtered:
                col_check, col_text, col_cat, col_edit, col_del = st.columns([0.5, 5, 1.2, 0.6, 0.6])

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
                    st.markdown(f'<span class="{text_style}" style="font-size:15px">{todo["text"]}</span>', unsafe_allow_html=True)

                with col_cat:
                    color = CAT_COLORS[todo["category"]]
                    bg = CAT_BG[todo["category"]]
                    st.markdown(
                        f'<span class="cat-badge" style="background:{bg};color:{color}">{todo["category"]}</span>',
                        unsafe_allow_html=True
                    )

                with col_edit:
                    if st.button("✏️", key=f"edit_{todo['id']}_{tab_idx}", help="수정"):
                        st.session_state.edit_id = todo["id"]
                        st.session_state.show_form = True
                        st.rerun()

                with col_del:
                    if st.button("🗑️", key=f"del_{todo['id']}_{tab_idx}", help="삭제"):
                        st.session_state.todos = [t for t in st.session_state.todos if t["id"] != todo["id"]]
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
    editing_todo = next((t for t in st.session_state.todos if t["id"] == st.session_state.edit_id), None)

form_title = "✏️ 할 일 수정" if editing_todo else "➕ 할 일 추가"

if st.session_state.show_form or editing_todo:
    with st.container(border=True):
        st.markdown(f"**{form_title}**")
        with st.form("todo_form", clear_on_submit=True):
            default_text = editing_todo["text"] if editing_todo else ""
            default_cat = editing_todo["category"] if editing_todo else "업무"

            text = st.text_input("할 일 내용", value=default_text, placeholder="할 일을 입력하세요", max_chars=100)
            category = st.radio("카테고리", CATEGORIES, index=CATEGORIES.index(default_cat), horizontal=True)

            col_cancel, col_save = st.columns([1, 2])
            with col_cancel:
                cancel = st.form_submit_button("취소", use_container_width=True)
            with col_save:
                save_btn = st.form_submit_button("저장", type="primary", use_container_width=True)

            if save_btn:
                if not text.strip():
                    st.warning("할 일 내용을 입력하세요.")
                else:
                    if editing_todo:
                        for t in st.session_state.todos:
                            if t["id"] == editing_todo["id"]:
                                t["text"] = text.strip()
                                t["category"] = category
                    else:
                        st.session_state.todos.append({
                            "id": int(datetime.now().timestamp() * 1000),
                            "text": text.strip(),
                            "category": category,
                            "completed": False,
                            "createdAt": datetime.now().isoformat()
                        })
                    save_todos(st.session_state.todos)
                    st.session_state.show_form = False
                    st.session_state.edit_id = None
                    st.rerun()

            if cancel:
                st.session_state.show_form = False
                st.session_state.edit_id = None
                st.rerun()

if not st.session_state.show_form and st.session_state.edit_id is None:
    if st.button("＋ 할 일 추가", type="primary", use_container_width=True):
        st.session_state.show_form = True
        st.rerun()
