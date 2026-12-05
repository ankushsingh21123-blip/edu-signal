"""Builds data/questions.csv. All rows are SYNTHETIC practice questions written
from templates for this demo. They are not real student data."""
import csv, random
random.seed(7)
NAMES = ["Asha", "Ravi", "Meera", "Kabir", "Isha", "Dev", "Tara", "Neel"]
ITEMS = ["apples", "pencils", "marbles", "stickers", "books", "balloons"]
T = {
 "math": [
  "{n} has {a} {i} and gets {b} more. How many {i} does {n} have now?",
  "What is {a} plus {b}?",
  "If {n} shares {a} {i} equally among {b} friends, how many does each friend get?",
  "Find the perimeter of a rectangle with length {a} and width {b}.",
  "What is {a} times {b}? Show the steps.",
  "Solve for x: x plus {a} equals {b}.",
 ],
 "science": [
  "Why do plants need sunlight to make food through photosynthesis?",
  "Which planet in the solar system is closest to the sun?",
  "What happens to water when it is heated to {a} degrees Celsius?",
  "Name the three states of matter and give one example of each.",
  "How do magnets attract iron objects?",
  "Why does the moon change shape across the month?",
 ],
 "english": [
  "Write a sentence using the word '{w}'.",
  "What is the plural of the noun '{w}'?",
  "Find the verb in this sentence: {n} runs to school every day.",
  "Which word is a synonym for '{w}'?",
  "Fix the spelling and grammar: {n} dont likes {i}.",
  "What is the opposite of the adjective '{w}'?",
 ],
 "gk": [
  "Who was the first prime minister of India?",
  "What is the capital city of {c}?",
  "Which river is the longest river in India?",
  "In which year did India become independent?",
  "Name the national animal and the national bird of India.",
  "Which ocean lies to the south of India?",
 ],
}
WORDS = ["happy", "child", "bright", "quick", "mouse", "tall", "gentle", "leaf"]
CAPS = ["France", "Japan", "Egypt", "Brazil", "Kenya", "Nepal"]
rows = []
for subject, temps in T.items():
    for k in range(55):
        t = temps[k % len(temps)]
        text = t.format(n=random.choice(NAMES), a=random.randint(2, 90), b=random.randint(2, 40),
                        i=random.choice(ITEMS), w=random.choice(WORDS), c=random.choice(CAPS))
        grade = random.randint(1, 8)
        if grade > 4:
            text += " Explain your reasoning in detail."
        rows.append((text, subject, grade))
random.shuffle(rows)
with open("data/questions.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["text", "subject", "grade"])
    w.writerows(rows)
print(len(rows), "rows")
