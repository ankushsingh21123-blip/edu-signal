"""Small from-scratch NLP models: multinomial Naive Bayes for subject, ridge-free
least squares on text features for grade level. Pure Python, no dependencies."""
import csv, math, os, random, re
from collections import Counter, defaultdict

DATA = os.path.join(os.path.dirname(__file__), "..", "data", "questions.csv")
TOKEN = re.compile(r"[a-z']+")
STOP = {"the", "a", "an", "is", "of", "to", "in", "and", "does", "do", "what", "how", "which", "it", "its", "for", "with", "this"}


def tokenize(text):
    return [t for t in TOKEN.findall(text.lower()) if t not in STOP]


def load(path=DATA):
    with open(path, newline="") as f:
        return [(r["text"], r["subject"], int(r["grade"])) for r in csv.DictReader(f)]


def split(rows, test_frac=0.25, seed=1):
    rows = rows[:]
    random.Random(seed).shuffle(rows)
    cut = int(len(rows) * (1 - test_frac))
    return rows[:cut], rows[cut:]


class NaiveBayes:
    def fit(self, rows):
        self.classes = sorted({r[1] for r in rows})
        self.prior = {}
        self.counts = defaultdict(Counter)
        self.totals = Counter()
        self.vocab = set()
        n = len(rows)
        for text, label, _ in rows:
            self.prior[label] = self.prior.get(label, 0) + 1
            for tok in tokenize(text):
                self.counts[label][tok] += 1
                self.totals[label] += 1
                self.vocab.add(tok)
        self.prior = {c: math.log(v / n) for c, v in self.prior.items()}
        return self

    def scores(self, text):
        v = len(self.vocab)
        toks = tokenize(text)
        out = {}
        for c in self.classes:
            s = self.prior[c]
            for t in toks:
                s += math.log((self.counts[c][t] + 1) / (self.totals[c] + v))
            out[c] = s
        return out

    def predict_proba(self, text):
        sc = self.scores(text)
        m = max(sc.values())
        ex = {c: math.exp(s - m) for c, s in sc.items()}
        z = sum(ex.values())
        return {c: ex[c] / z for c in ex}

    def predict(self, text):
        sc = self.scores(text)
        return max(sc, key=sc.get)


def features(text):
    words = TOKEN.findall(text.lower())
    n = max(len(words), 1)
    digits = sum(ch.isdigit() for ch in text)
    return [1.0, n / 10.0, sum(len(w) for w in words) / n / 5.0, digits / 5.0]


def solve(A, b):
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(M[r][i]))
        M[i], M[p] = M[p], M[i]
        d = M[i][i] or 1e-12
        M[i] = [x / d for x in M[i]]
        for r in range(n):
            if r != i:
                f = M[r][i]
                M[r] = [x - f * y for x, y in zip(M[r], M[i])]
    return [M[i][n] for i in range(n)]


class GradeRegressor:
    def fit(self, rows, lam=1e-3):
        X = [features(r[0]) for r in rows]
        y = [r[2] for r in rows]
        k = len(X[0])
        A = [[sum(x[i] * x[j] for x in X) + (lam if i == j else 0) for j in range(k)] for i in range(k)]
        b = [sum(x[i] * t for x, t in zip(X, y)) for i in range(k)]
        self.w = solve(A, b)
        return self

    def predict(self, text):
        v = sum(w * f for w, f in zip(self.w, features(text)))
        return min(8.0, max(1.0, v))


def accuracy(model, rows):
    return sum(model.predict(r[0]) == r[1] for r in rows) / len(rows)


def confusion(model, rows):
    m = defaultdict(Counter)
    for text, label, _ in rows:
        m[label][model.predict(text)] += 1
    return {a: dict(b) for a, b in m.items()}


def mae(reg, rows):
    return sum(abs(reg.predict(r[0]) - r[2]) for r in rows) / len(rows)


def build():
    rows = load()
    train, test = split(rows)
    nb = NaiveBayes().fit(train)
    reg = GradeRegressor().fit(train)
    base = sum(r[2] for r in train) / len(train)
    metrics = {
        "train_rows": len(train), "test_rows": len(test),
        "subject_accuracy": round(accuracy(nb, test), 4),
        "confusion": confusion(nb, test),
        "grade_mae": round(mae(reg, test), 3),
        "grade_mae_mean_baseline": round(sum(abs(base - r[2]) for r in test) / len(test), 3),
        "note": "Synthetic template data. Accuracy shows the pipeline works, not real-world performance.",
    }
    return nb, reg, metrics
