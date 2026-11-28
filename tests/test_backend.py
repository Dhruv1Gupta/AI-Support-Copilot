"""End-to-end backend test on a throwaway SQLite DB.  Usage: python tests/test_backend.py"""
import sys, os, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd
from bot import config
from bot.db import DB
from bot.retriever import Retriever
from bot.service import answer_question

tmp = os.path.join(tempfile.mkdtemp(), "t.db")
db = DB(backend="sqlite", sqlite_path=tmp)
n = db.replace_kb(pd.read_excel(config.EXCEL_PATH, sheet_name="Knowledge_Base"))
active = db.load_kb()
assert n == 29 and len(active) == 28, (n, len(active))      # Draft row excluded
ret = Retriever(active)

r = answer_question(db, ret, "s1", "How do I reset my password?", [])
assert r["answered"] and r["sources"][0]["id"] == 1 and "15 minutes" in r["answer"]

r2 = answer_question(db, ret, "s1", "what about for enterprise?", [{"role": "user", "content": "what are the pricing plans"}])
assert r2["answered"], r2                                     # short follow-up uses previous question

r3 = answer_question(db, ret, "s1", "what is the weather in Mumbai today", [])
assert not r3["answered"] and r3["sources"] == []
tid = db.create_ticket(r3["log_id"], "what is the weather in Mumbai today", "a@b.com")
db.set_ticket_status(tid, "Resolved")
db.set_feedback(r["log_id"], 1)

r4 = answer_question(db, ret, "s1", "How do I reset my password?", [], provider="ollama")   # no server -> graceful fallback
assert r4["answered"] and r4["provider"] == "offline" and "LLM unavailable" in r4["answer"]

r5 = answer_question(db, ret, "s1", "connection timeout port 3306 firewall", [])        # Draft article must stay hidden
assert not any(s["id"] == 29 for s in r5["sources"])

logs, tk = db.logs(), db.tickets()
assert len(logs) == 5 and logs["answered"].sum() >= 3
assert tk.iloc[0]["status"] == "Resolved" and logs[logs["id"] == r["log_id"]].iloc[0]["feedback"] == 1
print("ALL BACKEND TESTS PASSED  |  logs:", len(logs), " tickets:", len(tk))
