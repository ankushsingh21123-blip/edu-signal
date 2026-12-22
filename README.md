# EduSignal

Small machine-learning service for an ed-tech setting: it classifies the subject of a practice question and estimates its grade level.

- `ml/model.py`: multinomial Naive Bayes (Laplace smoothing) for subject, and a least-squares regressor on three text features for grade. Pure Python, no dependencies.
- `data/generate.py`: builds `data/questions.csv` (220 rows).
- `api/index.py`: HTTP API (`POST /api/predict`, `GET /api/predict?text=...`, `GET /api/metrics`).
- `tests/test_model.py`: unit tests (`python -m unittest discover -s tests`).

## Honest limits
The dataset is synthetic. It is generated from templates, so the near-perfect subject accuracy only shows the pipeline works. Grade labels are random with a small length effect, so the grade model beats the mean baseline only modestly. Do not read either number as real-world performance.

AI assistance was used while building this project.

Deployed on Vercel (Python serverless API + static frontend).

## Try it
[Open the practice dashboard](https://edu-signal-ten.vercel.app/). Try “What is the capital city of Japan?” The demo predicts the subject and grade, without answering the question. Use sample questions without personal information.

Run `python -m unittest discover -s tests` from the project root to check model behaviour, invalid requests, HTTP predictions, and parity between the two static entry points. With Playwright and Google Chrome available, `python tests/browser.py` also exercises the local dashboard at three widths, including an edit while a prediction is pending and a keyboard retry after a simulated outage.
