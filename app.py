import uuid
import pandas as pd
import streamlit as st

from bot import config
from bot.db import DB, normalize_kb
from bot.retriever import Retriever
from bot.service import answer_question

st.set_page_config(page_title="AI Support Copilot", page_icon="🤖", layout="wide")


# ---------- cached resources ----------
@st.cache_resource(show_spinner="Connecting to database…")
def get_db():
    return DB()


def build_retriever(db):
    kb = db.load_kb(only_active=True)
    return Retriever(kb), len(kb)


try:
    db = get_db()
except Exception as e:
    st.error(f"Could not connect to the **{config.DB_BACKEND}** database: {e}")
    st.info("Start MySQL with `docker compose up -d`, or set `DB_BACKEND=sqlite` in your `.env` file for a zero-setup demo.")
    st.stop()

# auto-seed an empty KB from the bundled Excel file so the app works on first run
if db.load_kb(only_active=False).empty:
    try:
        db.replace_kb(pd.read_excel(config.EXCEL_PATH, sheet_name="Knowledge_Base"))
    except Exception as e:
        st.warning(f"Knowledge base is empty and `{config.EXCEL_PATH}` could not be loaded: {e}")

if "retriever" not in st.session_state:
    st.session_state.retriever, st.session_state.kb_size = build_retriever(db)
if "session_id" not in st.session_state:
    st.session_state.session_id = uuid.uuid4().hex[:12]
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content":
                                  "Hi! I'm your assistant. Ask me about accounts, billing, API, security or HR policies."}]

# ---------- sidebar ----------
with st.sidebar:
    st.header("⚙️ Settings")
    provider = st.selectbox("LLM provider", ["offline", "ollama", "groq"],
                            index=["offline", "ollama", "groq"].index(config.LLM_PROVIDER)
                            if config.LLM_PROVIDER in ("offline", "ollama", "groq") else 0,
                            help="offline = no LLM (always works). ollama = free local model. groq = free API tier.")
    st.caption(f"Database: **{db.backend}** · Active KB articles: **{st.session_state.kb_size}**")
    if provider == "groq" and not config.GROQ_API_KEY:
        st.warning("Set GROQ_API_KEY in .env")
    if st.button("🗑️ New conversation", use_container_width=True):
        st.session_state.messages = st.session_state.messages[:1]
        st.session_state.session_id = uuid.uuid4().hex[:12]
        st.rerun()

tab_chat, tab_dash, tab_tickets, tab_admin = st.tabs(["💬 Chat", "📊 Analytics", "🎫 Tickets", "🛠️ Admin (Knowledge Base)"])

# ---------- CHAT ----------
with tab_chat:
    st.subheader("AI Support Copilot")
    for i, m in enumerate(st.session_state.messages):
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
            if m.get("sources"):
                with st.expander(f"📚 Sources · confidence {m['confidence']:.0%} · {m['provider']}"):
                    for s in m["sources"]:
                        st.markdown(f"**KB#{s['id']} · {s['topic']}** ({s['category']})")
            if m["role"] == "assistant" and m.get("log_id") and m.get("answered"):
                c1, c2, _ = st.columns([1, 1, 8])
                if c1.button("👍", key=f"up{i}"):
                    db.set_feedback(m["log_id"], 1); st.toast("Thanks for the feedback!")
                if c2.button("👎", key=f"dn{i}"):
                    db.set_feedback(m["log_id"], -1); st.toast("Noted — we'll improve this answer.")
            if m["role"] == "assistant" and m.get("log_id") and not m.get("answered"):
                with st.form(f"ticket{i}"):
                    email = st.text_input("Your email (so we can reply)", key=f"em{i}")
                    if st.form_submit_button("🎫 Create support ticket"):
                        if "@" in email and "." in email:
                            tid = db.create_ticket(m["log_id"], m["question"], email.strip())
                            st.success(f"Ticket #{tid} created. We'll email you soon.")
                        else:
                            st.error("Please enter a valid email.")

    if prompt := st.chat_input("Ask a question…"):
        history = [{"role": x["role"], "content": x["content"]} for x in st.session_state.messages[1:]]
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.spinner("Thinking…"):
            try:
                res = answer_question(db, st.session_state.retriever, st.session_state.session_id,
                                      prompt, history, provider)
            except Exception as e:
                res = {"answer": f"Sorry, something went wrong: {e}", "sources": [], "confidence": 0,
                       "answered": True, "log_id": None, "provider": "error"}
        st.session_state.messages.append({"role": "assistant", "content": res["answer"],
                                          "sources": res["sources"], "confidence": res["confidence"],
                                          "provider": res["provider"], "log_id": res["log_id"],
                                          "answered": res["answered"], "question": prompt})
        st.rerun()

# ---------- ANALYTICS ----------
with tab_dash:
    logs = db.logs()
    if logs.empty:
        st.info("No conversations yet — ask something in the Chat tab.")
    else:
        total = len(logs)
        answered = int(logs["answered"].sum())
        fb = logs["feedback"].dropna()
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Questions", total)
        c2.metric("Answered by bot", f"{answered / total:.0%}")
        c3.metric("Helpful (👍 rate)", f"{(fb > 0).mean():.0%}" if len(fb) else "–")
        c4.metric("Avg latency", f"{logs['latency_ms'].mean():.0f} ms")

        kb = db.load_kb(only_active=False).set_index("id")["topic"]
        top = logs[logs["kb_id"].notna()].groupby("kb_id").size().sort_values(ascending=False).head(8)
        left, right = st.columns(2)
        with left:
            st.markdown("**Most asked topics**")
            st.bar_chart(pd.Series(top.values, index=[kb.get(int(i), str(i)) for i in top.index]))
        with right:
            st.markdown("**❓ Unanswered questions (add these to your KB!)**")
            un = logs[logs["answered"] == 0][["question", "confidence", "created_at"]].head(15)
            st.dataframe(un, use_container_width=True, hide_index=True) if not un.empty else st.success("None 🎉")
        st.download_button("⬇️ Download chat logs (CSV)", logs.to_csv(index=False).encode(), "chat_logs.csv", "text/csv")

# ---------- TICKETS ----------
with tab_tickets:
    t = db.tickets()
    if t.empty:
        st.info("No tickets yet. A ticket is offered whenever the bot can't find an answer.")
    else:
        st.dataframe(t, use_container_width=True, hide_index=True)
        c1, c2, c3 = st.columns([1, 1, 1])
        tid = c1.selectbox("Ticket #", t["id"].tolist())
        new_status = c2.selectbox("Status", ["Open", "In Progress", "Resolved"])
        if c3.button("Update status"):
            db.set_ticket_status(int(tid), new_status); st.rerun()

# ---------- ADMIN ----------
with tab_admin:
    st.subheader("Knowledge Base (stored in " + db.backend + ")")
    st.dataframe(db.load_kb(only_active=False), use_container_width=True, hide_index=True)
    up = st.file_uploader("Upload an updated Excel file (.xlsx, sheet 'Knowledge_Base' or the first sheet)", type=["xlsx"])
    mode = st.radio("Import mode", ["Replace everything", "Add / update by id"], horizontal=True)
    if up and st.button("🚀 Import to database", type="primary"):
        try:
            xl = pd.ExcelFile(up)
            sheet = "Knowledge_Base" if "Knowledge_Base" in xl.sheet_names else xl.sheet_names[0]
            new = normalize_kb(xl.parse(sheet))
            if mode.startswith("Add"):
                cur = db.load_kb(only_active=False)
                new = pd.concat([cur[~cur["id"].isin(new["id"])], new]).sort_values("id")
            n = db.replace_kb(new)
            st.session_state.retriever, st.session_state.kb_size = build_retriever(db)
            st.success(f"Imported {n} rows. The chatbot is already using the new knowledge.")
            st.rerun()
        except Exception as e:
            st.error(f"Import failed: {e}")
