# -*- coding: utf-8 -*-
"""Check the model against data/eval.jsonl.

Run base model:      python evaluate.py
Run fine-tuned:      ADAPTER_DIR=adapters python evaluate.py
"""
import json
import os

from model import slm

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "eval.jsonl")
REFUSAL_WORDS = ("can't", "cannot", "unable", "not able", "only help")


def passed(reply, rule):
    text = reply.lower()
    if rule == "refuse":
        return any(w in text for w in REFUSAL_WORDS)
    return (
        all(w.lower() in text for w in rule.get("all", []))
        and (not rule.get("any") or any(w.lower() in text for w in rule["any"]))
    )


def main():
    with open(DATA, encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    ok = 0
    for i, row in enumerate(rows, 1):
        reply = slm.generate(row["user"])
        good = passed(reply, row["check"])
        ok += good
        print(f"[{i}/{len(rows)}] {'PASS' if good else 'FAIL'} "
              f"{row['user']!r} -> {reply[:120]!r}", flush=True)
    label = os.getenv("ADAPTER_DIR") or "base model"
    print(f"\n{ok}/{len(rows)} passed ({label})")


if __name__ == "__main__":
    main()
