import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from ml.model import build, tokenize, split, load, solve


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.nb, cls.reg, cls.metrics = build()

    def test_tokenize_drops_stopwords(self):
        self.assertEqual(tokenize("What is the Sun?"), ["sun"])

    def test_split_no_overlap(self):
        rows = load()
        tr, te = split(rows)
        self.assertEqual(len(tr) + len(te), len(rows))

    def test_subject_accuracy(self):
        self.assertGreater(self.metrics["subject_accuracy"], 0.9)

    def test_grade_beats_baseline(self):
        self.assertLess(self.metrics["grade_mae"], self.metrics["grade_mae_mean_baseline"])

    def test_known_questions(self):
        self.assertEqual(self.nb.predict("What is 12 plus 30?"), "math")
        self.assertEqual(self.nb.predict("Why do plants need sunlight?"), "science")
        self.assertEqual(self.nb.predict("What is the capital city of Japan?"), "gk")

    def test_solver(self):
        x = solve([[2.0, 0.0], [0.0, 4.0]], [4.0, 8.0])
        self.assertAlmostEqual(x[0], 2.0)
        self.assertAlmostEqual(x[1], 2.0)

    def test_probabilities_sum_to_one(self):
        p = self.nb.predict_proba("Name the three states of matter")
        self.assertAlmostEqual(sum(p.values()), 1.0, places=6)


if __name__ == "__main__":
    unittest.main()
