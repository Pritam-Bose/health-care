# -*- coding: utf-8 -*-
"""LoRA fine-tune on data/train.jsonl -> ./adapters

Run:  python finetune.py --steps 60
Use:  ADAPTER_DIR=adapters python -m uvicorn main:app --port 8000
"""
import argparse
import json
import os

import torch
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer

from model import MODEL_ID, SYSTEM_PROMPT

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "train.jsonl")
OUT = os.path.join(HERE, "adapters")
MAX_LEN = 256  # our examples max out at ~195 tokens


def examples(tok):
    with open(DATA, encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    for row in rows:
        prompt = tok.apply_chat_template(
            [{"role": "system", "content": SYSTEM_PROMPT},
             {"role": "user", "content": row["user"]}],
            tokenize=False,
            add_generation_prompt=True,
        )
        prompt_ids = tok(prompt)["input_ids"]
        answer_ids = tok(row["assistant"] + tok.eos_token)["input_ids"]
        # -100 labels make the loss ignore the prompt: the model only learns the answer
        labels = ([-100] * len(prompt_ids) + answer_ids)[:MAX_LEN]
        yield (prompt_ids + answer_ids)[:MAX_LEN], labels


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=60)
    ap.add_argument("--accum", type=int, default=4)
    args = ap.parse_args()

    torch.set_num_threads(4)  # fewer OpenMP arenas = less commit charge on a RAM-tight box
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, dtype=torch.bfloat16)
    model = get_peft_model(model, LoraConfig(
        r=8, lora_alpha=16, lora_dropout=0.05, task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    ))
    # recompute activations in backward instead of storing them; needed to fit in ~6 GB free RAM
    model.gradient_checkpointing_enable()
    model.enable_input_require_grads()
    model.print_trainable_parameters()
    model.train()

    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=2e-4)
    data = list(examples(tok))
    step = micro = 0
    while step < args.steps:
        for ids, labels in data:
            out = model(input_ids=torch.tensor([ids]), labels=torch.tensor([labels]))
            (out.loss / args.accum).backward()
            micro += 1
            if micro == args.accum:
                opt.step()
                opt.zero_grad()
                micro = 0
                step += 1
                print(f"step {step}/{args.steps} loss {out.loss.item():.4f}", flush=True)
                # this box crashes on commit-charge randomness; keep a usable adapter if it dies mid-run
                if step % 5 == 0:
                    model.save_pretrained(OUT)
                if step >= args.steps:
                    break

    model.save_pretrained(OUT)
    print("saved adapter to", OUT)


if __name__ == "__main__":
    main()
