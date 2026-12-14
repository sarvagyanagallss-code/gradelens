from pathlib import Path
import numpy as np
import pandas as pd

COURSES = [
    ("CS60050", "Machine Learning", "CS", 4, [0.16, 0.28, 0.28, 0.16, 0.07, 0.03, 0.02]),
    ("CS40003", "Data Analytics", "CS", 4, [0.22, 0.30, 0.25, 0.13, 0.06, 0.03, 0.01]),
    ("CS60057", "Natural Language Processing", "CS", 4, [0.18, 0.27, 0.26, 0.16, 0.08, 0.03, 0.02]),
    ("CS60045", "Artificial Intelligence", "CS", 4, [0.14, 0.24, 0.29, 0.18, 0.09, 0.04, 0.02]),
    ("HS30035", "Economic Development", "Economics", 3, [0.26, 0.32, 0.24, 0.11, 0.04, 0.02, 0.01]),
    ("HS30074", "Financial Economics", "Finance", 3, [0.19, 0.29, 0.27, 0.14, 0.06, 0.03, 0.02]),
    ("BM40002", "Corporate Finance", "Finance", 3, [0.21, 0.31, 0.25, 0.13, 0.06, 0.03, 0.01]),
    ("BM60015", "Derivatives & Risk Mgmt", "Finance", 3, [0.12, 0.22, 0.28, 0.20, 0.10, 0.05, 0.03]),
    ("IM60031", "Marketing Management", "Product", 3, [0.25, 0.34, 0.23, 0.11, 0.04, 0.02, 0.01]),
    ("EP60020", "Product Design & Strategy", "Product", 3, [0.28, 0.33, 0.22, 0.10, 0.04, 0.02, 0.01]),
    ("MA60012", "Statistical Inference", "Data", 4, [0.11, 0.21, 0.27, 0.21, 0.11, 0.05, 0.04]),
    ("AI60004", "Deep Learning Foundations", "AI", 4, [0.17, 0.26, 0.27, 0.17, 0.08, 0.03, 0.02]),
]

SEMESTERS = ["Autumn 2023", "Spring 2024", "Autumn 2024", "Spring 2025"]
GRADES = ["EX", "A", "B", "C", "D", "P", "F"]


def generate_dataset(output_path: Path = Path("data/course_grades.csv")) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    rows = []

    for code, name, dept, credits, base_probs in COURSES:
        probs = np.array(base_probs, dtype=float)
        for sem in SEMESTERS:
            class_size = int(rng.integers(55, 160))
            noisy_probs = np.clip(probs + rng.normal(0, 0.015, size=len(probs)), 0.005, None)
            noisy_probs = noisy_probs / noisy_probs.sum()
            counts = rng.multinomial(class_size, noisy_probs)

            row = {
                "course_code": code,
                "course_name": name,
                "department": dept,
                "credits": credits,
                "semester": sem,
            }
            for grade, count in zip(GRADES, counts):
                row[grade] = int(count)
            rows.append(row)

    df = pd.DataFrame(rows)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    return df


if __name__ == "__main__":
    generate_dataset()
    print("Generated data/course_grades.csv")
