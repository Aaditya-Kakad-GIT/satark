# Data notes

Raw files live in WSL at `~/data/satark/raw/<dataset>/`. They are never committed to this repo (see `.gitignore`).

Licence and page row counts were read from each dataset page on 3 Dec 2026. The "counted" column is filled in after download by running our own count, not copied from the page.

## Datasets

| # | Dataset | Licence | Rows (page) | Rows (counted) | Synthetic? | Use |
|---|---------|---------|-------------|----------------|------------|-----|
| 1 | [anmolshrivastav/scam_ham_india_14_languages](https://huggingface.co/datasets/anmolshrivastav/scam_ham_india_14_languages) | MIT | 14,000 (train 12,600 / test 1,400) | 12,600 train + 1,400 test | Yes | Training |
| 2 | [Ridham115/indian-scam-sms-synthetic-audited](https://huggingface.co/datasets/Ridham115/indian-scam-sms-synthetic-audited) | CC-BY-4.0 | 1,580 (797 scam / 783 safe) | 1,580 | Yes | Training + validation |
| 3 | [DatasetNewUser/Indian_Cyber_Scam_PhoneCall_Hinglish_Dataset](https://huggingface.co/datasets/DatasetNewUser/Indian_Cyber_Scam_PhoneCall_Hinglish_Dataset) | Apache-2.0 | 10,000 | 10,000 | Not stated | Training (Hinglish) |
| 4 | [Spam SMS in Hindi Language (IEEE DataPort)](https://ieee-dataport.org/documents/spam-sms-hindi-language), DOI 10.21227/5y8x-n678 | CC BY 4.0 | 3,894 | not counted, skipped | Not stated | Training |
| 5 | Satark real test set (hand-labelled) | Ours | 0 so far | TODO | No | **Test only, never trained on** |

## Columns (datasets 1 to 3 confirmed on the downloaded files; dataset 4 from the page viewer)

1. `text`, `label` (0 safe, 1 scam; checked on the downloaded data, English plus Assamese, Odia and Telugu rows), `language`. 14 languages, about 1,000 rows each, Marathi included.
2. `row_id`, `text`, `label`, `original_label`, `scam_type`, `language`, `generator`, `topic`, `audit_action`. Labels are words (`scam` / `safe`).
3. `text`, `label` (0 safe, 1 scam; checked on the downloaded data), `scam_category`, `caller_type`, `audio_duration`, `urgency_level`, `contains_blackmail`, `language_style`. `language_style` is always `hinglish`, so it carries no information.
4. `Message`, `Label` (`Hindi.csv`).

## Things to watch

- **Duplicates (counted 4 Dec):** dataset 1 train 970, test 54; dataset 3 378; dataset 2 none.
- **Train/test overlap (dataset 1):** 87 test messages also appear in train (checked 5 Dec). Remove them from train before training, or measure on a cleaned test.
- **Labels in datasets 1 and 3 are exactly 50/50** (6,300/6,300, 700/700, 5,000/5,000), so they were built balanced, not collected naturally.
- **Label codes differ:** dataset 2 uses words, datasets 1 and 3 use 0 (safe) and 1 (scam). Map them to one scheme before combining.
- **Dataset 2** asks users to link the repository and the project that produced it, and says the terms of the text-generation providers may restrict some uses.
- **Dataset 2 labels** follow `label_rubric.md`. A blind LLM judge (it never saw `original_label`) and human/assistant reviewers (Phase 3.5) applied it. Scam means the message deceives the reader to get money, an OTP/credentials or a risky action. Borderline messages were removed, not guessed. 1,350 of 1,580 rows were not individually reviewed. It is not clear that any human checked rows.
- **Dataset 3** is phone-call text, not SMS, and does not say whether the text is real or generated. The card mentions `source` and `language` columns that the file does not have. 378 exact duplicates found. The safe calls are everyday family and work talk, so the negatives are easy.
- **Dataset 4** needs an IEEE DataPort subscription to download (checked 4 Dec). Skipped. Satark trains on datasets 1 to 3 only.
- Datasets 1 and 2 are synthetic. Accuracy on them says little about real messages; only dataset 5 measures that.

## Attribution (needed for CC BY datasets 2 and 4)

- Ridham115, *indian-scam-sms-synthetic-audited*, Hugging Face, CC BY 4.0.
- Ponnekanty Y. R. T., Sahoo A., Puthiyaveettil F. S., Elangovan R., Abirami A. M., *Spam SMS in Hindi Language*, IEEE DataPort, doi:10.21227/5y8x-n678, CC BY 4.0.