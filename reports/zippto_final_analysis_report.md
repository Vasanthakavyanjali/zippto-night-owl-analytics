# Zippto Night Owl Analytics
## Final Project Analysis Report

**Business Question:** Are late-night orders making or losing money?

**Analysis Period:** 28 September – 22 November 2026  
**Dataset Period:** 3 August – 23 November 2026  
**Technology:** Python, Pandas, SQLite, SQL, Streamlit, SciPy, Statsmodels

---

## 1. Executive Summary

This project evaluates the financial performance of Zippto's midnight-to-4 AM grocery delivery service across Bengaluru, Mumbai, Gurugram, and Hyderabad.

The analysis covers order performance, customer behaviour, delivery quality, refunds, contribution margin, and a free-delivery experiment.

The main finding is that night delivery generates customer engagement but is currently not contribution-margin positive after accounting for rider costs, packaging costs, and fixed night store costs.

The free-delivery experiment increased night-order frequency, but the additional orders did not translate into better contribution per assigned customer.

**Overall recommendation:** Do not introduce permanent free night delivery in its current form. Improve order economics and test targeted promotions.

## 2. Project Objectives

1. Evaluate night and day order performance.
2. Identify data quality issues and clean the raw dataset.
3. Calculate contribution margin by hour band and city.
4. Analyse customer repeat behaviour and refunds.
5. Evaluate the free-delivery experiment.
6. Build an interactive business dashboard.
7. Provide actionable recommendations to the business.

## 3. Data Quality and Cleaning

The raw dataset contained 340,249 order records.

### 3.1 Data Quality Findings

| Data issue | Finding | Treatment |
|---|---:|---|
| Test orders | 917 | Excluded |
| Duplicate extra rows in genuine data | 3,685 | Removed |
| UTC-stamped timestamps | 102,224 | Converted to IST |
| City name variations | Multiple spellings | Standardized |
| Refund transactions | 10,128 raw rows | Retained as negative transactions |
| Missing promo codes | 280,899 | Retained as optional values |
| Missing delivery minutes | 18,921 | Not replaced with zero |

Refund transactions were retained because they represent actual financial reversals. Refund records were linked to their original delivered orders using the order ID and the `-R` suffix.

### 3.2 City Standardization

The following variations were standardized:

- Bengaluru, Bangalore, BLR → Bengaluru
- Mumbai, Bombay → Mumbai
- Gurugram, Gurgaon → Gurugram
- Hyderabad, Hyd → Hyderabad

### 3.3 Timestamp Standardization

The `legacy_pos` source contained UTC timestamps. These were converted to Indian Standard Time by adding 5 hours and 30 minutes.

The `app` source timestamps were interpreted as IST.

### 3.4 Cleaning Results

| Metric | Count |
|---|---:|
| Raw order rows | 340,249 |
| Test rows excluded | 917 |
| Genuine duplicate extra rows removed | 3,685 |
| Cleaned order records | 335,647 |
| Delivered orders | 316,981 |
| Refunded records | 10,005 |
| Cancelled records | 8,661 |

The cleaned dataset contains no repeated order IDs or test orders.

## 4. Business Analysis

### 4.1 Delivered Orders

Total delivered orders after cleaning:

**316,981**

### 4.2 Net GMV by City Since Launch

| Rank | City | Gross GMV (₹) | Refund GMV (₹) | Net GMV (₹) |
|---:|---|---:|---:|---:|
| 1 | Bengaluru | 32,768,928.70 | -645,156.96 | 32,123,771.74 |
| 2 | Mumbai | 29,750,190.00 | -586,162.51 | 29,164,027.49 |
| 3 | Gurugram | 17,351,666.92 | -334,294.26 | 17,017,372.66 |
| 4 | Hyderabad | 17,133,019.82 | -317,167.30 | 16,815,852.52 |

Bengaluru generated the highest net GMV.

### 4.3 Night Order Share

- Total delivered orders since launch: 173,726
- Night orders: 29,343
- Night order share: **16.89%**

Night orders are defined as orders placed from 00:00 inclusive to before 04:00 IST.

### 4.4 Average Order Value

| Hour Band | Orders | GMV (₹) | AOV (₹) |
|---|---:|---:|---:|
| Day | 144,383 | 83,063,651.18 | 575.30 |
| Night | 29,343 | 13,940,154.26 | 475.08 |

Night AOV is ₹100.22 lower than day AOV.

### 4.5 On-Time Delivery

| Hour Band | Total Orders | On-Time Orders | On-Time % |
|---|---:|---:|---:|
| Day | 144,383 | 96,136 | 66.58% |
| Night | 29,343 | 23,566 | 80.31% |

Night delivery performance is better by 13.73 percentage points.

### 4.6 Contribution Margin

The contribution margin calculation uses:

**Net Revenue = 22% × (GMV − Discounts) + Delivery Fee**

Refund adjustments are included in net revenue.

**Contribution Margin = Net Revenue − Rider Cost − Packaging Cost − Fixed Night Store Cost**

Fixed night store costs:
- Night-enabled stores: 16
- Cost per store per night: ₹2,300
- Reporting period: 56 nights
- Total fixed night store cost: ₹2,060,800

| Metric | Day | Night |
|---|---:|---:|
| Delivered orders | 144,383 | 29,343 |
| Net revenue after refunds (₹) | 19,736,432.55 | 3,253,201.95 |
| Rider cost (₹) | 5,026,270 | 1,701,894 |
| Packaging cost (₹) | 1,010,681 | 205,401 |
| Fixed night store cost (₹) | 0 | 2,060,800 |
| Total contribution margin (₹) | 13,699,481.55 | -714,893.05 |
| Margin per order (₹) | 94.88 | -24.36 |

**Finding:** Day orders are contribution-margin positive, while night orders are contribution-margin negative after fixed night store costs.

### 4.7 City with the Most Negative Night Margin

| City | Night Orders | Contribution Margin (₹) | Margin per Order (₹) |
|---|---:|---:|---:|
| Hyderabad | 5,061 | -276,700.42 | -54.67 |
| Gurugram | 5,239 | -280,221.90 | -53.49 |
| Mumbai | 8,973 | -110,717.87 | -12.34 |
| Bengaluru | 10,070 | -47,252.86 | -4.69 |

Hyderabad has the most negative contribution margin per night order.

Bengaluru is closest to break-even.

### 4.8 Night Repeat Rate

- Night customers: 8,968
- Repeat night customers: 7,687
- Night repeat rate: **85.72%**

This indicates strong repeat behaviour among customers who placed night orders.

### 4.9 Refund Rate

| Hour Band | Gross GMV (₹) | Refunded GMV (₹) | Refund Rate |
|---|---:|---:|---:|
| Day | 83,063,651.18 | 1,503,782.75 | 1.81% |
| Night | 13,940,154.26 | 378,998.28 | 2.72% |

Night orders have a refund rate 0.91 percentage points higher than day orders.

### 4.10 Duplicate Rows Removed

**3,685 extra duplicate rows** were removed from genuine order data after excluding test orders.

### 4.11 UTC-Stamped Raw Rows

**102,224 rows** contained UTC-stamped timestamps from the legacy POS source.

### 4.12 Free-Delivery Experiment: Initial Order Frequency

| Experiment Group | Assigned Users | Night Orders | Night Orders per User |
|---|---:|---:|---:|
| Control | 20,902 | 13,589 | 0.6501 |
| Free Delivery | 21,098 | 15,754 | 0.7467 |

Free delivery generated **14.86% higher night-order frequency per assigned user**.

This is a descriptive comparison; the statistical evaluation is presented in Section 5.

## 5. Experiment Analysis

### 5.1 Randomization Checks

The experiment included:
- Control: 20,902 users
- Free delivery: 21,098 users

Randomization balance was checked using city and signup-month distributions.

| Variable | Chi-Square Statistic | P-Value |
|---|---:|---:|
| City | 2.4062 | 0.492489 |
| Signup Month | 21.514 | 0.089168 |

No statistically significant imbalance was detected in these observed characteristics.

This does not establish balance across every possible unobserved characteristic.

### 5.2 Customer-Level Experiment Results

| Metric | Control | Free Delivery |
|---|---:|---:|
| Assigned users | 20,902 | 21,098 |
| Night buyers | 4,426 | 4,542 |
| Night conversion | 21.18% | 21.53% |
| Night orders | 13,589 | 15,754 |
| Orders per assigned user | 0.6501 | 0.7467 |
| Orders per night buyer | 3.0703 | 3.4685 |
| AOV | ₹474.54 | ₹475.54 |
| Variable contribution per user | ₹38.44 | ₹25.71 |

### 5.3 Statistical Significance

| Metric | Difference: Free − Control | 95% Confidence Interval | P-Value |
|---|---:|---:|---:|
| Night conversion | +0.35 percentage points | -0.43 to +1.14 pp | 0.377279 |
| Orders per assigned user | +0.0966 | +0.0670 to +0.1262 | <0.001 |
| Variable contribution per assigned user | -₹12.73 | -₹14.35 to -₹11.12 | <0.001 |
| AOV per night buyer | -₹0.45 | -₹6.45 to +₹5.56 | 0.884462 |

The p-values displayed as zero in the original rounded output for some tests are reported here as less than 0.001, not as literal zero.

AOV is calculated among night buyers only, so it should be interpreted cautiously because the buyer population may be affected by the treatment.

### 5.4 Novelty Effect Over Eight Weeks

| Week | Control Orders/User | Free Orders/User | Lift |
|---:|---:|---:|---:|
| 1 | 0.0794 | 0.1084 | +36.5% |
| 2 | 0.0789 | 0.1003 | +27.1% |
| 3 | 0.0851 | 0.0954 | +12.1% |
| 4 | 0.0790 | 0.0904 | +14.4% |
| 5 | 0.0801 | 0.0883 | +10.2% |
| 6 | 0.0815 | 0.0917 | +12.5% |
| 7 | 0.0819 | 0.0880 | +7.4% |
| 8 | 0.0843 | 0.0842 | -0.1% |

The free-delivery advantage declined over the experiment period. This pattern is consistent with a novelty effect, although the trend alone does not prove its cause.

### 5.5 Experiment Conclusion

Free delivery increased night-order frequency, but:
- Conversion did not improve significantly.
- AOV remained almost unchanged.
- Variable contribution per assigned user decreased by ₹12.73.
- The order-frequency advantage nearly disappeared by Week 8.

The current free-delivery strategy should not be rolled out permanently without changes to its economics.

## 6. Dashboard

An interactive Streamlit dashboard was developed with five sections:

1. Overview
2. City Analysis
3. Trends
4. Customer & Delivery
5. Order Details

The dashboard includes multiple-selection filters for:
- City
- Week
- Hour band
- Experiment group

It displays KPIs, financial summaries, charts, customer behaviour, delivery metrics, and order-level records.

## 7. Business Recommendations

### Recommendation 1: Improve Night Order Economics

Night contribution margin is -₹24.36 per order after fixed store costs.

Review rider cost, packaging cost, minimum basket values, and store operating costs.

### Recommendation 2: Focus on Hyderabad and Gurugram

These cities have the most negative night contribution margin per order.

Investigate city-level demand, rider availability, and store utilization before expanding night operations.

### Recommendation 3: Improve Refund Performance

Night refund rate is 2.72%, compared with 1.81% during the day.

Investigate refund reasons and identify operational issues that can be corrected.

### Recommendation 4: Avoid Permanent Free Night Delivery

Free delivery increased order frequency but reduced variable contribution per assigned user.

Consider targeted promotions, minimum basket requirements, and limited-time incentives.

### Recommendation 5: Monitor Long-Term Customer Behaviour

The 85.72% night repeat rate indicates strong engagement among night buyers.

Continue monitoring repeat purchases and daytime ordering behaviour of night customers.

## 8. Risks and Limitations

- The experiment covers eight weeks and may not capture long-term customer behaviour.
- Randomization checks covered observed city and signup-month distributions, not every possible characteristic.
- AOV comparisons among buyers are conditional on purchasing.
- Fixed night store costs are allocated across store-nights, including nights without orders.
- The financial results depend on the provided cost assumptions and gross margin percentage.
- The observed weekly decline in free-delivery lift is consistent with novelty effects but does not establish causation.
- A negative allocated contribution margin does not necessarily mean every individual night order loses money; fixed operating costs are shared across orders.

## 9. AI Usage and Validation

AI assistance was used to support SQL development, Python debugging, data analysis, dashboard development, and interpretation of results.

The outputs were checked using:
- SQL result validation.
- Python calculations.
- Data quality checks.
- Automated Pytest tests.
- Cross-checks of business metrics against the cleaned SQLite database.

**Example of an AI error and correction:** An initial fixed-cost calculation counted only 16 stores instead of multiplying the 16 night-enabled stores by all 56 reporting nights. This understated fixed cost. The calculation was corrected to include 896 store-nights, giving the correct total fixed cost of ₹2,060,800.

## 10. Final Conclusion

Zippto's night delivery service has customer engagement potential, supported by a strong repeat rate and better on-time delivery performance.

However, night orders have lower AOV, higher refunds, and negative contribution margin after fixed night store costs.

The free-delivery experiment increased order frequency but reduced contribution per assigned user, with the frequency advantage declining over time.

**Final business decision:** Optimize night operations and test targeted incentives rather than expanding permanent free night delivery in its current form.

---

**Project:** Zippto Night Owl Analytics  
**Author:** N. Vasantha Kavyanjali