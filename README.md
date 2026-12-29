# Satark

Satark (सतर्क, "alert") checks a suspicious SMS or WhatsApp message and explains in plain words why it looks like a scam, and what to do next. It is built for messages in Marathi, Hindi, English and Hinglish.

**Try it: https://satark-ymne.onrender.com**

It runs on a free server that sleeps when idle, so the first check after a quiet spell can take a minute or two.

## What it does

- Gives a verdict: "Likely scam", "Suspicious" or "No known scam pattern found"
- Names one of 7 scam types, or says it is not sure
- Explains the warning signs found in the message
- Lists next steps, including the 1930 helpline and cybercrime.gov.in

Replies are in English only for now.

## How it works

```mermaid
flowchart LR
    U[Paste a message] --> W[Nuxt web page]
    W --> A[FastAPI /v1/check]
    A --> R[Hide links, phone numbers, UPI IDs, OTPs]
    R --> M1[Model 1: scam or not]
    M1 -->|looks like a scam| M2[Model 2: which type]
    M1 --> E[Rule-based explanation and next steps]
    M2 --> E
    E --> W
```

A separate model detects the language from the message. Satark does not save your message.

The explanation and safety steps come from fixed, hand-checked rules, not from a language model, so it cannot invent a wrong step.

## Run it locally

Needs Python 3.12 and Node 24.

```bash
pip install -r requirements.txt
uvicorn api.main:app --reload      # API on http://127.0.0.1:8000/docs
```

In a second terminal:

```bash
cd web
npm install
npm run dev                        # page on http://localhost:3000
```

Tests:

```bash
pip install -r requirements-dev.txt
pytest
```

## API

`POST /v1/check` with `{"text": "..."}` (1 to 2,000 characters) returns `language`, `verdict`, `confidence`, `scam_type`, `explanation`, `next_steps` and `disclaimer`.

## Known limitations

- **It can miss scams**, especially ones that read like normal chat or a normal company notice.
- It can flag real notices that use the same words as scams. It cannot check whether a link belongs to the real company.
- It is weaker on Hindi, Marathi and Hinglish than on English, because few real examples were available.
- The test on private, hand-labelled messages is small (70), and only 20 of them are Hindi, Hinglish or Marathi.
- Redaction uses patterns, so it can miss private details such as names and addresses.
- The language detector mixes up some Hinglish and English messages. Its training script is not in this repository yet.

## Data

The first model was trained on open datasets, combined into one table of 14,016 messages. Version 2 adds about 5,900 real messages (see `data-notes.md`). Part of the data is synthetic and templated: one source has 10,000 rows made from only about 743 unique texts. Each dataset and its licence will be listed in `data-notes.md`.

## Results on 1,000 real messages

Tested on 1,000 real messages collected from public datasets (478 scams, 522 safe), none of them copied from training. The labels were checked by Claude, not by a second person.

| Model | Recall | Precision | Safe messages wrongly flagged |
|-------|--------|-----------|-------------------------------|
| v1 (mostly made-up training data) | 0.77 | 0.76 | 22% |
| v2 (made-up + real training data) | 0.93 | 0.92 | 8% |

- **Hindi and Marathi are still the weak spot.** v2 alone did worse on them, so messages in Indian scripts stay on v1. That rule was added after seeing this test, so the v2 score is slightly generous. On the Hindi, Hinglish and Marathi part it catches 23 of 34 scams and wrongly flags 11 of 23 safe messages.
- **New scam wording is harder.** On the 54 scams least like the training data it caught 39.
- Many test scams follow the same templates as the training data, as real scams do, so expect lower scores on brand-new scams.

## Baseline results

Two baselines, tested on a private 70-message exam set (50 English, 10 Hindi/Hinglish, 10 Marathi) that the model never sees in training. Recall matters most for Satark, because a missed scam is worse than a false alarm.

| Model | Test set | Precision | Recall |
|-------|----------|-----------|--------|
| Keyword rules | Exam set | 0.77 | 0.60 |
| Keyword rules | Training data | 0.83 | 0.57 |
| TF-IDF character n-grams + logistic regression | Exam set | 1.00 | 0.88 |
| TF-IDF character n-grams + logistic regression | Validation split | 0.99 | 0.99 |

TF-IDF model on the exam set, by language:

| Language | Messages | Precision | Recall |
|----------|----------|-----------|--------|
| English | 50 | 1.00 | 0.87 |
| Hindi / Hinglish | 10 | 1.00 | 1.00 |
| Marathi | 10 | 1.00 | 0.80 |

Hindi and Marathi have only 10 rows each, so those numbers are noisy.

**Leakage-safe split:** many messages are near-copies (same text with digits or links changed). They are grouped by a fingerprint (lowercase, links to `URL`, digits to `0`), and a whole group goes to either train or validation. That gave 8,121 groups from 14,016 rows, 11,084 rows for training and 2,932 for validation, with no group in both. The validation score is still optimistic, because translations of the same message can land on both sides, so the exam set is the honest number.



### Error analysis (validation set)

Model: TF-IDF character n-grams + logistic regression. Run on the validation split (not the exam set).

- 14 of 1,631 scams were missed (recall about 0.99) and 11 safe messages were flagged as scams.
- Every missed scam still scored 0.35 or higher for "scam", and every false alarm scored at most 0.67. The mistakes are close calls, not confident errors.
- Validation is an easy test because it shares near-copies and translations with training, so the exam set (recall 0.88) is the more honest number.
- Miss rates per language are low everywhere. With groups this small (20 to 54 scams per scam type) the rates are only a clue.

**Why the model gets it wrong**

| # | Type | What the message is | Likely reason |
|---|------|--------------------|----------------|
| 1 | Missed scam | Tamil in English letters, a "friend" asking for an OTP | Reads like friendly chat; only "OTP" is a scam word |
| 2 | Missed scam | Telugu in English letters, a KBC lottery gift | Scam words are outweighed by chatty Telugu words |
| 3 | Missed scam | English bank-account-on-hold alert | Looks like a real bank notice; no link, money or number |
| 4 | Missed scam | Hindi registration-fee message | Formal notice style with a reference code |
| 5 | Missed scam | HR-style request for PAN card and cheque by email | Friendly opening; a fake company email looks real to a letter-piece model |
| 6 | False alarm | Hinglish bill notice with an amount and phone number | Same words as bill scams |
| 7 | False alarm | Airtel data-quota notice asking to check the app | "Check the app" is a common scam move |
| 8 | False alarm | Personal grocery list containing "bhej" (send) | "bhej" probably appeared in many training scams |
| 9 | False alarm | Tata Capital pre-approved loan | Same words as loan scams |
| 10 | False alarm | PhonePe KYC reminder with a link and deadline | Scam-shaped, and the model cannot check the real domain |

**Takeaway:** the model catches scams with loud surface signals, but misses scams that sound like normal chat or normal company notices, and it flags real notices that use the same words as scams. The reasons above are hypotheses from reading the messages, not yet checked against the model weights.

### Scam-type model (v2)

A second model labels flagged scams with one of 7 types (digital arrest, KYC/bank update, courier/customs, prize/lottery, electricity bill, loan app, job task). It uses the same TF-IDF + logistic regression setup as the scam-or-safe model, with `class_weight="balanced"`. It only runs on messages the first model calls a scam, because it has no "safe" class and would otherwise invent a type.

**Validation (288 typed scam messages, group split):** accuracy 0.95, macro F1 0.93. Weakest type: `prize_lottery` (F1 0.86), often confused with `kyc_bank_update`.

**Label fix.** One message template appeared with four different `scam_type` labels, though every copy was a parcel/clearance-charge scam. I relabelled those rows as `courier_customs` (14 train, 7 val) in cleaned copies; the original files are untouched. Accuracy rose from 0.93 to 0.95, but part of that rise comes from correcting the answer key, not from a better model. The number of correct `prize_lottery` predictions did not change.

**Calibration.** Raw confidence was too low: on validation, messages scored 0.37 were right 79% of the time. I fitted a sigmoid calibrator on one half of validation and checked it on the other half, with the split by group so no near-duplicates cross over. On the held-out half, 87 of 144 messages moved into the top confidence bin (above 0.9), where average confidence was 0.97 and accuracy 1.00. The lower bins are still slightly underconfident, but they hold few rows. Validation is easy and the held-out half is small, so this is a check of the method and not a final guarantee.

**Exam set (multilingual).** The exam set has no ground-truth scam types, so type accuracy is not measured yet. Confidence is much lower than on validation: of the 35 scams that the first model flagged, about a third scored below 0.5. English was the most confident (5 of 26 below 0.5), while Marathi and Hinglish were the least (7 of 9 below 0.5). Both are small samples. Low confidence on unfamiliar text is the intended behaviour: the app should say "not sure which kind of scam" below 0.5 instead of showing a type.

**Next:** hand-label the true type of the exam scams, then repeat the calibration check on them; look for other templates with inconsistent labels; add Marathi and Hinglish examples.

### Language detector

Character n-grams + logistic regression over 14 languages. Validation accuracy 0.98 on 2,932 messages. English: precision 0.86, recall 0.99. Hinglish: precision 0.99, recall 0.92. It made 47 mistakes, and 39 of them were messages labelled Hinglish but predicted English, all from one source where the labels look wrong. The labels were left as they are.

## Licence

MIT. See [LICENSE](LICENSE).