# 🌙 Zippto Night Owl Analytics
### Are Late-Night Orders Making or Losing Money?

## 1. Project Overview

Zippto is a 10-minute grocery delivery platform that launched midnight-to-4 AM delivery across four cities.

The objective of this project is to evaluate whether late-night deliveries are profitable, understand customer behaviour, and determine whether free delivery encourages additional night orders.

This project uses SQL, Python, Pandas, SQLite, and Streamlit to analyse approximately 340,000 raw order records over 16 weeks.

## 2. Business Objectives

- Evaluate the profitability of night-time orders.
- Compare day and night delivery performance.
- Analyse customer retention and repeat ordering.
- Measure the impact of free delivery using an experiment.
- Identify cities with the highest night-time losses.
- Provide data-driven recommendations to the CFO.

## 3. Technology Stack

| Category | Tools |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Database | SQLite |
| Query Language | SQL |
| Dashboard | Streamlit |
| Visualization | Streamlit Charts |
| Statistical Analysis | SciPy, Statsmodels |
| Testing | Pytest |
| Development | VS Code, GitHub |

## 4. Dataset

The dataset contains approximately 340,000 raw order records covering 16 weeks.

**Main tables:**
- Orders
- Customers
- Stores
- Riders
- Experiment Assignment
- Rider Cost by Hour
- Cost Sheet

The analysis period for the night delivery launch is 28 September to 22 November 2026.

## 5. Data Cleaning and Preparation

The following data quality issues were investigated and addressed:

- Removed test orders.
- Removed duplicate order records.
- Standardized city names.
- Converted UTC timestamps into IST.
- Preserved refunds as separate negative transactions.
- Checked missing values and validated order statuses.

### Cleaning Results

| Metric | Result |
|---|---:|
| Raw order rows | 340,249 |
| Test rows excluded | 917 |
| Duplicate rows removed from genuine data | 3,685 |
| Cleaned order records | 335,647 |
| Delivered orders after cleaning | 316,981 |
| UTC-stamped raw rows | 102,224 |

## 6. Business Analysis and Key Findings

### Day vs Night Performance

| Metric | Day | Night |
|---|---:|---:|
| Delivered orders | 144,383 | 29,343 |
| Average Order Value | ₹575.30 | ₹475.08 |
| On-time delivery | 66.58% | 80.31% |
| Contribution margin per order | ₹94.88 | -₹24.36 |
| Refund rate | 1.81% | 2.72% |

### Key Insights

- Night orders account for 16.89% of delivered orders since launch.
- Night Average Order Value is ₹100.22 lower than day orders.
- Night deliveries have a higher on-time delivery rate.
- Night orders have a higher refund rate.
- Night operations generate a negative contribution margin after allocating fixed night store costs.
- Hyderabad has the most negative night contribution margin per order at -₹54.67.
- Bengaluru is closest to break-even at -₹4.69 per night order.

### Customer Behaviour

- Night customers: 8,968
- Repeat night customers: 7,687
- Night repeat rate: 85.72%

## 7. Free Delivery Experiment

The experiment compares customers assigned to free night delivery with customers in the control group.

| Metric | Control | Free Delivery |
|---|---:|---:|
| Assigned users | 20,902 | 21,098 |
| Night orders | 13,589 | 15,754 |
| Night orders per assigned user | 0.6501 | 0.7467 |
| Night conversion | 21.18% | 21.53% |
| AOV | ₹474.54 | ₹475.54 |
| Variable contribution per user | ₹38.44 | ₹25.71 |

### Experiment Findings

- Free delivery group generated 14.86% more night orders per assigned user.
- Night conversion improvement was not statistically significant.
- AOV remained almost unchanged.
- Variable contribution per assigned user decreased by ₹12.73.
- The order-frequency advantage declined from 36.5% in Week 1 to approximately zero in Week 8.

**Recommendation:** Avoid a permanent free night delivery rollout in its current form. Consider targeted promotions and minimum-order thresholds, followed by another controlled experiment.

## 8. Interactive Dashboard

The Streamlit dashboard provides:

- Overall performance KPIs.
- Day vs Night comparisons.
- City-wise performance.
- Hourly and weekly trends.
- Customer repeat rate.
- Delivery performance.
- Order-level details.
- Multiple-selection filters for city, week, hour band, and experiment group.

## 9. Project Structure

```text
zippto_night_owl/
│
├── data/
│   └── raw/
│
├── dashboard/
│   └── app.py
│
├── notebooks/
│
├── sql/
│   ├── 02_data_cleaning.sql
│   └──
│
├── src/
│   ├── import_data.py
│   └── experiment_statistics.py
│
├── tests/
│   ├── test_import_data.py
│   ├── test_cleaned_data.py
│   └── test_experiment_analysis.py
│
├── reports/
│
├── zippto.db
└── README.md
```

## 10. How to Run the Project

### Step 1: Clone the repository

```bash
git clone [YOUR_GITHUB_REPOSITORY_URL]
cd zippto_night_owl
```

### Step 2: Create and activate a virtual environment

```bash
python -m venv .venv
```

Windows:

```cmd
.venv\Scripts\activate
```

### Step 3: Install dependencies

```bash
pip install pandas numpy matplotlib seaborn sqlalchemy pymysql jupyter streamlit scipy statsmodels pytest
```

### Step 4: Import the dataset

Ensure the dataset is extracted into the `data/raw/` directory, then run:

```bash
python src/import_data.py
```

### Step 5: Run tests

```bash
python -m pytest tests -v
```

### Step 6: Launch the dashboard

```bash
streamlit run dashboard/app.py
```

## 11. Testing

The project currently includes 19 automated tests covering:

- Database import validation.
- Data cleaning validation.
- Duplicate and test-order checks.
- Experiment assignment validation.
- Customer-level experiment metrics.
- Weekly experiment analysis.

**Test result: 19 passed.**

## 12. Business Recommendation

Night delivery creates customer engagement and has a strong repeat rate, but current night operations are not contribution-margin positive after fixed store costs.

Free delivery increases order frequency but reduces contribution per assigned user, without a statistically significant improvement in night conversion.

The recommended approach is to optimize night-time operating costs, improve order economics, and test targeted promotions rather than introduce permanent free delivery.

## 13. Project Deliverables

- SQL data cleaning and business analysis.
- Python data processing and statistical analysis.
- Automated testing.
- Interactive Streamlit dashboard.
- Business analysis report.
- CFO recommendation memo.

---

**Author:** N. Vasantha Kavyanjali

**GitHub Repository:** https://github.com/Vasanthakavyanjali/zippto-night-owl-analytics

**Live Dashboard:** https://zippto-night-owl-analytics-zpjwtylmkza66mq3cscgzd.streamlit.app