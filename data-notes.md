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

## Columns (from the page viewers; confirm after download)

1. `text`, `label` (0 ham, 1 scam), `language`. 14 languages, about 1,000 rows each, Marathi included.
2. `row_id`, `text`, `label`, `original_label`, `scam_type`, `language`, `generator`, `topic`, `audit_action`.
3. `text`, `label`, `scam_category`, `caller_type`, `audio_duration`, `urgency_level`, `contains_blackmail`, `language_style`.
4. `Message`, `Label` (`Hindi.csv`).

## Things to watch

- **Dataset 2** asks users to link the repository and the project that produced it, and says the terms of the text-generation providers may restrict some uses.
- **Dataset 3** does not say whether the text is real or generated. Its card lists columns (`source`, `language`) that the viewer does not show, and sample rows repeat the same sentences. Check for duplicates before training.
- **Dataset 4** needs an IEEE DataPort subscription to download. If it can't be accessed, Satark trains on datasets 1 to 3 only.
- Datasets 1 and 2 are synthetic. Accuracy on them says little about real messages; only dataset 5 measures that.

## Attribution (needed for CC BY datasets 2 and 4)

- Ridham115, *indian-scam-sms-synthetic-audited*, Hugging Face, CC BY 4.0.
- Ponnekanty Y. R. T., Sahoo A., Puthiyaveettil F. S., Elangovan R., Abirami A. M., *Spam SMS in Hindi Language*, IEEE DataPort, doi:10.21227/5y8x-n678, CC BY 4.0.
