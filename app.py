from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

from data.generate_sample_data import generate_dataset
from src.analytics import (
    GRADE_ORDER,
    GRADE_POINTS,
    aggregate_courses,
    compute_metrics,
    simulate_cgpa,
)

st.set_page_config(page_title="GradeLens — Course Analytics", layout="wide")

DATA_PATH = Path("data/course_grades.csv")


@st.cache_data
def load_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        return generate_dataset(DATA_PATH)
    return pd.read_csv(DATA_PATH)


raw_df = load_data()

st.title("GradeLens: Course Grade Analytics & CGPA Simulator")
st.caption("Explore historical grade distributions, compare electives, and simulate semester GPA impact.")

# Sidebar filters
st.sidebar.header("Filters")
departments = sorted(raw_df["department"].unique())
selected_depts = st.sidebar.multiselect("Departments", departments, default=departments)

semesters = list(raw_df["semester"].unique())
selected_sems = st.sidebar.multiselect("Semesters", semesters, default=semesters)

filtered_df = raw_df[
    raw_df["department"].isin(selected_depts) & raw_df["semester"].isin(selected_sems)
]

if filtered_df.empty:
    st.warning("No courses match the selected filters.")
    st.stop()

agg_df = aggregate_courses(filtered_df)
agg_df["label"] = agg_df["course_code"] + " — " + agg_df["course_name"]

tab1, tab2, tab3 = st.tabs(
    ["Course Explorer", "Elective Comparator", "What-If CGPA Simulator"]
)

# --- TAB 1: Course Explorer ---
with tab1:
    selected_label = st.selectbox("Select a course", agg_df["label"].tolist())
    course_row = agg_df[agg_df["label"] == selected_label].iloc[0]
    course_code = course_row["course_code"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Mean GPA (10-pt)", f"{course_row['mean_gpa']:.2f}")
    c2.metric("Top Grades (EX + A)", f"{course_row['top_grade_pct']:.1f}%")
    c3.metric("Grading Volatility (σ)", f"{course_row['std_dev']:.2f}")
    c4.metric("Difficulty Tier", course_row["difficulty_tier"])

    col_left, col_right = st.columns(2)

    with col_left:
        dist_df = pd.DataFrame(
            {
                "Grade": GRADE_ORDER,
                "Students": [int(course_row[g]) for g in GRADE_ORDER],
            }
        )
        dist_df["Percentage"] = (
            dist_df["Students"] / dist_df["Students"].sum() * 100
        ).round(1)
        fig_bar = px.bar(
            dist_df,
            x="Grade",
            y="Students",
            text="Percentage",
            title=f"Aggregated Grade Distribution ({course_row['total_students']} students)",
            color="Grade",
        )
        fig_bar.update_traces(texttemplate="%{text}%", textposition="outside")
        fig_bar.update_layout(showlegend=False)
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_right:
        sem_df = compute_metrics(
            filtered_df[filtered_df["course_code"] == course_code]
        )
        fig_trend = px.line(
            sem_df,
            x="semester",
            y="mean_gpa",
            markers=True,
            title="Semester-by-Semester Mean GPA Trend",
            labels={"semester": "Semester", "mean_gpa": "Mean GPA"},
        )
        fig_trend.update_yaxes(range=[5, 10])
        st.plotly_chart(fig_trend, use_container_width=True)

# --- TAB 2: Elective Comparator ---
with tab2:
    st.subheader("Compare Electives Side-by-Side")
    default_picks = agg_df["label"].tolist()[:3]
    compare_labels = st.multiselect(
        "Pick 2 to 4 courses to compare", agg_df["label"].tolist(), default=default_picks
    )

    if len(compare_labels) >= 2:
        comp_subset = agg_df[agg_df["label"].isin(compare_labels)]
        melted = comp_subset.melt(
            id_vars=["course_code", "total_students"],
            value_vars=GRADE_ORDER,
            var_name="Grade",
            value_name="Count",
        )
        melted["Share (%)"] = (melted["Count"] / melted["total_students"] * 100).round(1)

        fig_comp = px.bar(
            melted,
            x="Grade",
            y="Share (%)",
            color="course_code",
            barmode="group",
            title="Grade Share Comparison (%)",
        )
        st.plotly_chart(fig_comp, use_container_width=True)

        st.dataframe(
            comp_subset[
                [
                    "course_code",
                    "course_name",
                    "department",
                    "credits",
                    "mean_gpa",
                    "std_dev",
                    "top_grade_pct",
                    "difficulty_tier",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )

    st.subheader("Grading Risk vs. Return Across Courses")
    fig_scatter = px.scatter(
        agg_df,
        x="std_dev",
        y="mean_gpa",
        size="total_students",
        color="department",
        hover_name="label",
        labels={
            "std_dev": "Grading Volatility (Lower = More Predictable)",
            "mean_gpa": "Mean GPA (Higher = More Lenient)",
        },
        title="Course Mean GPA vs. Grading Volatility",
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

# --- TAB 3: What-If CGPA Simulator ---
with tab3:
    st.subheader("Simulate Your Next Semester GPA")
    s1, s2 = st.columns(2)
    current_cgpa = s1.number_input("Current CGPA", 0.0, 10.0, 8.20, step=0.05)
    completed_credits = s2.number_input("Completed Credits", 0, 250, 80, step=1)

    sim_courses = st.multiselect(
        "Choose planned courses for next semester",
        agg_df["label"].tolist(),
        default=agg_df["label"].tolist()[:4],
    )

    planned = []
    if sim_courses:
        st.markdown("#### Target Grades")
        for label in sim_courses:
            row = agg_df[agg_df["label"] == label].iloc[0]
            cols = st.columns([3, 1, 2])
            cols[0].write(f"**{row['course_code']}** — {row['course_name']}")
            cols[1].write(f"{int(row['credits'])} credits")
            target_grade = cols[2].selectbox(
                f"Target grade for {row['course_code']}",
                GRADE_ORDER,
                index=1,
                key=f"grade_{row['course_code']}",
                label_visibility="collapsed",
            )
            planned.append((int(row["credits"]), GRADE_POINTS[target_grade]))

        sgpa, new_cgpa = simulate_cgpa(current_cgpa, int(completed_credits), planned)
        delta = round(new_cgpa - current_cgpa, 2)

        r1, r2, r3 = st.columns(3)
        r1.metric("Projected SGPA", f"{sgpa:.2f}")
        r2.metric("Projected CGPA", f"{new_cgpa:.2f}", delta=f"{delta:+.2f}")
        r3.metric("Semester Credits", sum(c for c, _ in planned))
