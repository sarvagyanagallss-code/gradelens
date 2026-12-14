# GradeLens — Course Grade Analytics & CGPA Simulator

An interactive Python & Streamlit analytics web app for exploring historical course grade distributions, evaluating grading consistency, comparing electives, and simulating SGPA/CGPA outcomes.

## Key Features
- **Course Explorer:** Grade histograms, top-grade share (`EX + A`), grading volatility (σ), and semester-over-semester GPA trends.
- **Elective Comparator:** Side-by-side grade share comparison and a *Mean GPA vs. Volatility* scatter plot.
- **What-If CGPA Simulator:** Interactive credit-weighted SGPA and CGPA projection tool.

## Run Locally
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python data/generate_sample_data.py
streamlit run app.py
```

## Run with Docker
```bash
docker build -t gradelens .
docker run -p 8501:8501 gradelens
```
