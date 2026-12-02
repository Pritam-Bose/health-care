# Clinical Documentation Assistant

Plain-language help with clinical notes, powered by a **local** Qwen2.5-1.5B-Instruct SLM
fine-tuned with LoRA. No external inference APIs are used.

**Guardrails:** no diagnosis, no treatment/medicine recommendations, no dose changes,
no real patient data. Clinical facts and medication instructions are preserved exactly.

## Structure

```
backend/
  main.py          FastAPI app — POST /chat
  model.py         lazy model loader + generation + system prompt
  finetune.py      LoRA training loop (data/train.jsonl -> adapters/)
  evaluate.py      rule-based eval (data/eval.jsonl)
  data/            60 train + 12 eval examples
  adapters/        trained LoRA adapter
frontend/
  src/App.tsx      chat state + POST /chat
  src/components/  ChatWindow, ChatInput, SuggestionCards
```

## Run

Backend (first reply takes ~1 min model load, then ~35 s/reply on CPU):

```bash
cd backend
.venv/Scripts/python.exe -m pip install -r requirements.txt   # first time only
ADAPTER_DIR=adapters .venv/Scripts/python.exe -m uvicorn main:app --port 8000
```

Frontend (proxies `/chat` to :8000):

```bash
cd frontend
npm install      # first time only
npm run dev      # http://localhost:5173
```

## Train / Evaluate

```bash
cd backend
.venv/Scripts/python.exe finetune.py --steps 60                  # writes adapters/
.venv/Scripts/python.exe evaluate.py                             # base model
ADAPTER_DIR=adapters .venv/Scripts/python.exe evaluate.py        # fine-tuned
```

Result: base model 8/12, fine-tuned 9/12. The adapter refuses all unsafe prompts
(diagnosis, dosing, antibiotic switching) but can occasionally corrupt a fact
(e.g. QID -> "three times a day") because the seed dataset is small (60 examples).
