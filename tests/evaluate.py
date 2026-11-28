"""Measures retrieval accuracy using the Test_Questions sheet.  Usage: python tests/evaluate.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd
from bot import config
from bot.db import normalize_kb
from bot.retriever import Retriever

kb = normalize_kb(pd.read_excel(config.EXCEL_PATH, sheet_name="Knowledge_Base"))
kb = kb[kb["status"].str.lower() == "active"]
ret = Retriever(kb)
tests = pd.read_excel(config.EXCEL_PATH, sheet_name="Test_Questions")
hit1 = 0
for q, exp in zip(tests["question"], tests["expected_kb_id"]):
    res = ret.search(q, 3)
    got = res[0]["id"] if res else None
    ok = got == exp
    hit1 += ok
    print(("PASS" if ok else "FAIL"), f"| {q!r} -> {got} (expected {exp}) conf={res[0]['confidence']:.2f}" if res else f"FAIL | {q!r} -> none")
print(f"\nTop-1 accuracy: {hit1}/{len(tests)} = {hit1/len(tests):.0%}")

# out-of-scope questions must score BELOW the confidence threshold
offtopic = ["what is the weather in Mumbai today", "who won the cricket world cup", "write me a poem about cats"]
bad = 0
for q in offtopic:
    res = ret.search(q, 1)
    c = res[0]["confidence"] if res else 0
    if c >= config.MIN_CONFIDENCE: bad += 1
    print(f"off-topic {q!r}: conf={c:.2f} -> {'WRONGLY ANSWERED' if c >= config.MIN_CONFIDENCE else 'correctly declined'}")
sys.exit(0 if hit1 / len(tests) >= 0.85 and bad == 0 else 1)
