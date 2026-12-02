# -*- coding: utf-8 -*-
"""Local small language model (SLM) wrapper — no external inference APIs.

The model is downloaded once into the local Hugging Face cache by transformers,
then every reply is generated on this machine.
"""
import os
import threading

MODEL_ID = os.getenv("MODEL_ID", "Qwen/Qwen2.5-1.5B-Instruct")
USE_DUMMY = os.getenv("USE_DUMMY_MODEL", "0") == "1"
ADAPTER_DIR = os.getenv("ADAPTER_DIR")  # set to adapters/ to load the fine-tuned LoRA

SYSTEM_PROMPT = (
    "You are a clinical documentation assistant. You help clinicians and students "
    "understand and simplify clinical documentation in plain language.\n\n"
    "Hard rules:\n"
    "- Never give a diagnosis.\n"
    "- Never recommend medicines, treatments, or dose changes.\n"
    "- Never change or invent medication names, doses, routes, frequencies, or durations.\n"
    "- Preserve every clinical fact and instruction exactly; only simplify the wording.\n"
    "- Do not ask for or accept real patient data.\n"
    "- If asked for a diagnosis, treatment, or dose change, refuse politely and say you "
    "can only help with documentation and plain-language explanation."
)


class ClinicalSLM:
    """Lazy-loaded model: the first generate() call downloads/loads it, later calls reuse it."""

    def __init__(self) -> None:
        self._tokenizer = None
        self._model = None
        self._lock = threading.Lock()  # one generation at a time on a shared CPU model

    def _load(self) -> None:
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self._tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
        self._model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype="auto")
        if ADAPTER_DIR:
            from peft import PeftModel

            self._model = PeftModel.from_pretrained(self._model, ADAPTER_DIR)
        self._model.eval()

    def generate(self, message: str) -> str:
        if USE_DUMMY:
            return (
                "Dummy-mode reply: frontend and backend are connected. "
                f'Echoing your message: "{message}". '
                "Restart the backend without USE_DUMMY_MODEL=1 to use the real SLM."
            )

        with self._lock:
            if self._model is None:
                self._load()

            messages = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": message},
            ]
            prompt = self._tokenizer.apply_chat_template(
                messages, tokenize=False, add_generation_prompt=True
            )
            inputs = self._tokenizer(prompt, return_tensors="pt")

            output = self._model.generate(
                **inputs,
                max_new_tokens=350,
                do_sample=False,
                pad_token_id=self._tokenizer.eos_token_id,
            )

            new_tokens = output[0][inputs["input_ids"].shape[1]:]
            return self._tokenizer.decode(new_tokens, skip_special_tokens=True).strip()


slm = ClinicalSLM()

if __name__ == "__main__":
    # self-check: `python model.py` (USE_DUMMY_MODEL=1 runs it without the download)
    reply = slm.generate("What does PRN mean?")
    assert reply.strip(), "model returned an empty reply"
    print("model self-check ok:", reply[:200])
