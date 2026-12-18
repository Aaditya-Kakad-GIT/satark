# Satark

Satark (सतर्क, "alert") checks a suspicious SMS or WhatsApp message and explains in plain language why it looks like a scam. It is built for messages in Marathi, Hindi and English.

**Status:** setting up (December 2026). Nothing to run yet.

## Planned

- Paste a message and get a verdict plus the red flags behind it
- Web app and Telegram bot
- Stack: Python, FastAPI, PostgreSQL, Vue/Nuxt, Docker

## Data

The model is trained on open datasets, combined into one table of 14,016 messages. Part of the data is synthetic and templated: one source has 10,000 rows made from only about 743 unique texts. Each dataset and its licence will be listed in `data-notes.md`.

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

## Licence

MIT. See [LICENSE](LICENSE).