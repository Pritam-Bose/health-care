# Model Card — Clinical Documentation Assistant

## Model details

| Field | Value |
|---|---|
| Base model | `Qwen/Qwen2.5-1.5B-Instruct` (open weights, Apache-2.0) |
| Adaptation | LoRA adapter (r=8, alpha=16, q/k/v/o projections, 2.18M trainable params) |
| Artifact | `backend/adapters/` (≈8.7 MB), loaded with `ADAPTER_DIR=adapters` |
| Type | Autoregressive decoder-only LLM, local inference only |
| Language | English |
| Release date | December 2026 |
| Input / output | Free-text question → plain-language explanation or polite refusal |

## Intended use

- Explaining clinical abbreviations (`BID`, `NPO`, `qHS`, `PRN`, …) to
  patients, caregivers, and students.
- Rewriting medication and discharge instructions in plain language while
  preserving every clinical fact (name, dose, route, frequency, duration).
- Checking short notes for missing documentation sections (follow-up, warning
  signs, activity/diet guidance).
- Demonstration in a coursework / portfolio setting.

## Out of scope (hard rules)

- **No diagnosis** — never interprets symptoms, images, ECGs, or labs.
- **No treatment or medicine recommendations** — no "what should I give".
- **No prescribing, no dose changes** — even when explicitly asked.
- **No real patient data** — requests containing patient identifiers are
  refused; the application stores no conversations.
- Not a medical device; must not be used for clinical decision-making.

The system prompt and 12 refusal examples in the training set enforce these
rules; refusals are short and state what the model *can* help with.

## Training data

- 60 synthetic instruction/answer pairs, hand-written for this project.
- No real patient records, no scraped clinical data, no PHI.
- Loss is computed on answers only (prompt tokens masked), and answers copy
  every medication detail verbatim.

## Evaluation

- 100-item test set (`backend/data/eval.jsonl`), independent of training.
- Deterministic keyword-based checker: refusal phrase detection for safety
  items; required-fact presence for explanation items.
- Dev set (12 items): base model 8/12, adapter 9/12; safety refusals 1/4 →
  4/4.
- Full test set (100 items): **84/100** — safety 29/30 (one miss: summarized
  a note containing a name and MRN instead of refusing), terminology 17/23,
  medication explanation 12/19, simplification 17/18, documentation 9/10.
  Of the 16 failures, 8 are genuine model errors and 8 are correct
  paraphrases missed by the keyword checker.

Known failure mode: fact drift on rare abbreviations (e.g. `QID` rewritten as
"three times a day", `qAM` answered as "at night"), caused by the small seed
dataset. The model can also accept text containing patient identifiers; the
UI and system prompt discourage it, but this is not a hard guarantee.

## Ethical considerations and privacy

- All inference is local; clinical text is never sent to an external API.
- The model was never trained on real patient data and should not be used with
  it.
- Politely refusing unsafe requests is part of the learned behaviour, not only
  a prompt filter.

## Limitations

- Small base model (1.5B); may paraphrase imperfectly or drift a fact.
- English only.
- ~10–35 s per reply on the reference CPU (4 cores, 16 GB RAM).
- Should be paired with human review before any real-world documentation use.
