# 🤖 AI Support Copilot — Excel + MySQL + Python (100% free stack)

A customer-support chatbot (the most requested LLM use case in the market) that answers **only from your
company knowledge base**, shows its sources, says "I don't know" instead of hallucinating, **raises support
tickets** for unanswered questions, collects 👍/👎 feedback and shows an **analytics dashboard**.

| Layer | Tool (all free) |
|---|---|
| Knowledge base editing | **Excel** (`data/Support_Knowledge_Base.xlsx`) |
| Storage | **MySQL 8** (Docker) — KB, chat logs, tickets, feedback |
| Retrieval | TF-IDF + keyword boost + confidence threshold (scikit-learn, no downloads) |
| LLM | `offline` (no LLM, always works) · **Ollama** (local) · **Groq** (free API key) |
| UI | Streamlit: Chat · Analytics · Tickets · Admin (upload Excel) |

## Quick start (5 minutes)
```bash
python -m venv venv
.\venv\Scripts\activate        # Windows  (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt

docker compose up -d                                # starts free MySQL   (skip if you use SQLite, see below)
python scripts/load_excel.py                        # Excel -> MySQL
streamlit run app.py
```
**No Docker / MySQL?** In `.env` set `DB_BACKEND=sqlite` — everything works with zero setup.
(The app also auto-loads the Excel file on first run if the table is empty.)

## Choose your LLM (in `.env` or the sidebar)
* `offline` – default. Returns the matching KB article. Perfect for a safe demo.
* `ollama` – install https://ollama.com, run `ollama pull llama3:latest`, set `LLM_PROVIDER=ollama`.
* `groq` – free key at https://console.groq.com, set `LLM_PROVIDER=groq` and `GROQ_API_KEY=...`
  (if the model name is retired, change `GROQ_MODEL` — see Groq's model list).
If an LLM is unreachable the bot automatically falls back to `offline`.

## Test it
```bash
python tests/evaluate.py       # 29 Excel test questions -> top-1 accuracy + off-topic refusal check
python tests/test_backend.py   # DB, logging, tickets, feedback, fallback (runs on temp SQLite)
```

## What changed vs. your original `Chat_bot.zip`
* **Bug fixed:** the app looked for `MySQL_Chatbot_Knowledge_Base_2.xlsx`, but your file was `MySQL_Chatbot_Knowledge_Base.xlsx`.
* Replaced raw substring counting (matched "api" inside other words) with TF-IDF + stemming + confidence score.
* Bot now **refuses off-topic questions** (confidence threshold) instead of guessing.
* MySQL is now the single source of truth: knowledge base, **chat logs, tickets, feedback**.
* Draft/Inactive articles are hidden from answers. Credentials moved from the UI to `.env`.
* Added: sources panel, follow-up memory, ticket escalation, analytics, CSV export, Excel upload, tests, Docker.

## Project layout
```
app.py                 Streamlit UI            bot/retriever.py  search + confidence
bot/service.py         question -> answer      bot/llm.py        offline / Ollama / Groq
bot/db.py              MySQL / SQLite          sql/schema.sql    tables
scripts/load_excel.py  Excel -> DB             scripts/make_excel.py  rebuilds sample Excel
data/…xlsx             KB + Test_Questions     tests/            evaluate.py, test_backend.py
```

## Resume bullet
*Built an AI Customer-Support Copilot (Python, Streamlit, MySQL, Excel, LLM/RAG) with confidence-gated answers,
ticket escalation and analytics; 29/29 top-1 retrieval accuracy on a custom test set.*

## Next upgrades (ideas)
Embeddings (sentence-transformers) for semantic search · login for admin tab · deploy on Streamlit Community Cloud
(use SQLite or a free cloud MySQL such as Aiven/TiDB Serverless).
