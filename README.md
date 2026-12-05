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
