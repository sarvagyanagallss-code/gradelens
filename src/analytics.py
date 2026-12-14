from typing import List, Tuple
import numpy as np
import pandas as pd

GRADE_POINTS = {"EX": 10, "A": 9, "B": 8, "C": 7, "D": 6, "P": 5, "F": 0}
GRADE_ORDER = ["EX", "A", "B", "C", "D", "P", "F"]


def compute_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Add total_students, mean_gpa, std_dev, top_grade_pct, fail_pct, and tier."""
    out = df.copy()
    counts = out[GRADE_ORDER].to_numpy(dtype=float)
    points = np.array([GRADE_POINTS[g] for g in GRADE_ORDER], dtype=float)

    totals = counts.sum(axis=1)
    safe_totals = np.where(totals > 0, totals, 1.0)

    mean_gpa = (counts * points).sum(axis=1) / safe_totals
    variance = (counts * (points - mean_gpa[:, None]) ** 2).sum(axis=1) / safe_totals
    std_dev = np.sqrt(variance)

    out["total_students"] = totals.astype(int)
    out["mean_gpa"] = np.round(mean_gpa, 2)
    out["std_dev"] = np.round(std_dev, 2)
    out["top_grade_pct"] = np.round((out["EX"] + out["A"]) / safe_totals * 100, 1)
    out["fail_pct"] = np.round(out["F"] / safe_totals * 100, 1)
    out["difficulty_tier"] = np.select(
        [out["mean_gpa"] >= 8.35, out["mean_gpa"] >= 7.65],
        ["Lenient", "Moderate"],
        default="Strict",
    )
    return out


def aggregate_courses(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate grade counts across semesters per course and compute metrics."""
    grouped = (
        df.groupby(["course_code", "course_name", "department", "credits"], as_index=False)[
            GRADE_ORDER
        ]
        .sum()
    )
    return compute_metrics(grouped).sort_values("mean_gpa", ascending=False)


def simulate_cgpa(
    current_cgpa: float,
    completed_credits: int,
    planned_courses: List[Tuple[int, int]],
) -> Tuple[float, float]:
    """Return (projected_sgpa, projected_cgpa) given planned (credits, grade_point) pairs."""
    sem_credits = sum(c for c, _ in planned_courses)
    if sem_credits == 0:
        return 0.0, round(current_cgpa, 2)

    sem_points = sum(c * gp for c, gp in planned_courses)
    sgpa = sem_points / sem_credits
    total_credits = completed_credits + sem_credits
    new_cgpa = (current_cgpa * completed_credits + sem_points) / total_credits
    return round(sgpa, 2), round(new_cgpa, 2)
