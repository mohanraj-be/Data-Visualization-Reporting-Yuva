# HR Analytics — Week 3: Data Visualization & Executive Reporting

An end-to-end People Analytics visualization and storytelling project translating statistical workforce findings (`N = 1,470` employees, 8 quarters from `2025 Q1` to `2026 Q4`) into executive dashboards and a comprehensive Word report tailored for non-technical HR stakeholders.

![Executive HR Static Dashboard](outputs/charts/00_executive_static_dashboard.png)

## Key Findings at a Glance

- **Overall Attrition:** `20.07%` (`295` exits out of `1,470` employees), representing **$18.65M** in estimated replacement cost.
- **Departmental Concentration:** **Sales (`29.32%`)** and **Customer Operations (`29.27%`)** drive **63.3%** of total turnover costs (`$11.81M`), compared to `11.83%` in R&D ($\chi^2 = 63.04, p < 0.001$).
- **#1 Controllable Driver (Overtime):** Employees working overtime leave at **39.60%** vs. **11.39%** for non-overtime staff (**3.48x relative risk**, $\chi^2 = 153.50, p < 0.001$, Cramér's $V = 0.323$).
- **Onboarding Cliff:** Employees with `< 1 year` tenure exit at **41.57%** (`36.20%` for `1–2 years`), and early-tenure staff logging overtime reach **65.71%** attrition.
- **Compensation vs. Non-Factors:** Below-peer pay (`CompaRatio` `0.95` vs `1.02`, Welch $t = -7.15, p < 0.001$) significantly predicts exits, whereas **Gender** ($p = 0.640$) and **Annual Training Hours** ($p = 0.656$) show no significant effect.

## Project Structure

```text
├── app.py                                    # Interactive Streamlit HR Analytics App
├── requirements.txt                          # Python dependencies
├── data/
│   ├── hr_analytics_dataset.csv              # Employee-level HR dataset (1,470 rows)
│   ├── quarterly_hr_trends.csv               # 8-quarter workforce flow metrics
│   └── statistical_summary.json              # Verified Chi-Square, t-test, ANOVA & KPI outputs
├── scripts/
│   ├── 01_generate_and_analyze.py            # Reproducible data generation & statistical testing
│   ├── 02_generate_charts.py                 # 7 annotated high-res PNG charts (220 DPI)
│   ├── 03_build_html_dashboard.py            # Builds self-contained offline Plotly HTML dashboard
│   └── 04_generate_word_report.py            # Generates formatted .docx executive report
└── outputs/
    ├── HR_Analytics_Week3_Report.docx        # Comprehensive Word report for HR leadership
    ├── hr_interactive_dashboard.html         # Portable offline interactive HTML dashboard
    └── charts/                               # Individual annotated PNG figures
```

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Re-run the full pipeline (optional — outputs are already pre-generated):**
   ```bash
   python scripts/01_generate_and_analyze.py
   python scripts/02_generate_charts.py
   python scripts/03_build_html_dashboard.py
   python scripts/04_generate_word_report.py
   ```
3. **Open the Portable Interactive HTML Dashboard:**
   Open `outputs/hr_interactive_dashboard.html` directly in any web browser (works completely offline with live Department, Work Mode, and Overtime filters).
4. **Launch the Streamlit App:**
   ```bash
   streamlit run app.py
   ```
