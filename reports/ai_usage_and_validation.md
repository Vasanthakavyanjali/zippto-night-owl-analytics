# AI Usage and Validation
## Zippto Night Owl Analytics

### 1. Where AI Helped

AI tools were used as development and analytical assistants throughout the project.

| Area | How AI Helped |
|---|---|
| SQL | Assisted in writing data cleaning and business analysis queries. |
| Python | Helped develop data import, processing, and statistical analysis scripts. |
| Data Cleaning | Helped identify duplicate records, timestamp inconsistencies, and city name variations. |
| Business Analysis | Assisted in interpreting contribution margin, refunds, repeat rates, and experiment results. |
| Statistics | Helped implement statistical tests and confidence intervals. |
| Dashboard | Assisted in developing the interactive Streamlit dashboard. |
| Documentation | Helped organize findings into the final report and CFO memo. |

### 2. How AI Outputs Were Validated

AI-generated outputs were not accepted without verification.

The following validation methods were used:

- Compared SQL query results with expected business metrics.
- Checked raw and cleaned record counts.
- Verified duplicate removal and timestamp conversion.
- Cross-checked contribution margin calculations.
- Validated experiment metrics using Python and statistical tests.
- Executed automated tests using Pytest.
- Compared dashboard KPIs against SQL analysis results.

The project achieved **19 passing automated tests** across data import, cleaning, and experiment analysis.

### 3. One Example Where AI Was Wrong

During the contribution margin calculation, an initial fixed-cost calculation counted only the 16 night-enabled stores.

However, the reporting period covered 56 nights.

The correct calculation was:

16 stores × 56 nights × ₹2,300 = ₹20,60,800.

The initial calculation therefore understated fixed costs.

This was identified and corrected by checking the reporting period and validating the store-night calculation.

### 4. My Learning

This project taught me that AI can accelerate SQL development, Python programming, statistical analysis, and dashboard creation.

However, AI-generated results must be checked against the original data, business definitions, and independent calculations.

I learned to use AI as an assistant rather than treating its outputs as automatically correct.

### 5. Conclusion

AI supported several stages of the Zippto Night Owl Analytics project, but the final business conclusions were based on validated data, SQL queries, statistical results, and automated tests.