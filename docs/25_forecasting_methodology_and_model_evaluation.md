# Phase 4 — Financial Forecasting Methodology, Rolling-Origin Backtesting & Model Evaluation

> **Forecasting Engine:** [`scripts/15_financial_forecasting_engine.py`](../scripts/15_financial_forecasting_engine.py)  
> **Executed Notebook:** [`notebooks/03_financial_forecasting_and_backtesting.ipynb`](../notebooks/03_financial_forecasting_and_backtesting.ipynb)  
> **Evaluation Leaderboard CSV:** [`reports/forecasts/model_backtest_evaluation.csv`](../reports/forecasts/model_backtest_evaluation.csv)  
> **3M / 6M / 12M Forecast CSV:** [`reports/forecasts/financial_forecasts_3m_6m_12m.csv`](../reports/forecasts/financial_forecasts_3m_6m_12m.csv)

## 1. Forecasting Design & Anti-Leakage Controls

1. **Complete-Month Training Only (`is_complete_month = 1`):** Models fit strictly through `2026-08` (`16` complete active revenue/procurement months; `17` complete OpEx months). The partial 15-day `2026-09` month is held out from parameter fitting and used as a live 15-day pace check (`AED 1,327,480.83` Option B sales already achieved in the first half of September 2026!).
2. **Expanding-Window Walk-Forward Backtesting:** Starting from `min_train = 8` complete months (`9` for OpEx), each model is refit step-by-step across every test origin (`2026-01` through `2026-08`) with zero look-ahead leakage and zero random train/test splitting.
3. **Honest Baseline Comparison:** Every statistical model is compared directly against `Naive_Last_Value` using **MAE**, **RMSE**, **WAPE %**, and **Forecast Bias**. Models are chosen strictly by out-of-sample backtest MAE (never cherry-picked for visual appeal).
4. **Non-Supported Metrics Excluded:** Company-wide Gross Profit, Net Profit, and Complete Cash Flow are intentionally excluded from forecasting because closing physical stock, post-Jan-2026 item-level COGS, 2026 AR/AP cash collections, rent, and depreciation are unavailable.

## 2. Champion Models Selected by Walk-Forward Backtesting

| Target Metric | Champion Model | Sample (`n`) | Test Origins | MAE (AED) | RMSE (AED) | WAPE (%) | Bias (AED) | Skill vs. Naive (%) |
| :--- | :--- | --: | --: | ---: | ---: | ---: | ---: | ---: |
| **Monthly Net Sales Revenue** | `Seasonal_Naive_Lag3` | 16 | 8 | 937,244.55 | 1,369,061.99 | 65.84% | +437,250.35 | +44.51% |
| **UAE Domestic Net Sales** | `Moving_Average_3M` | 16 | 8 | 871,813.85 | 1,397,033.77 | 69.51% | +2,047.35 | +43.62% |
| **KSA Export Sales (Zero-Rated)** | `Naive_Last_Value` | 16 | 8 | 257,673.00 | 540,242.32 | 152.14% | +257,673.00 | +0.00% |
| **Total Steel Procurement** | `Seasonal_Naive_Lag3` | 16 | 8 | 1,392,916.49 | 1,564,978.13 | 82.02% | -343,001.33 | +37.44% |
| **Verified Operating Expenses** | `Naive_Last_Value` | 17 | 8 | 20,707.02 | 23,754.30 | 33.17% | +3,652.34 | +0.00% |

## 3. Full Candidate Model Comparison Table

| Target | Model | MAE (AED) | RMSE (AED) | WAPE (%) | Bias (AED) | 4M Holdout MAE | Skill vs. Naive | Champion |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| KSA Export Sales (Zero-Rated) | `Naive_Last_Value` | 257,673.00 | 540,242.32 | 152.1% | +257,673.00 | 0.00 | +0.0% | **YES** |
| KSA Export Sales (Zero-Rated) | `Moving_Average_3M` | 366,836.65 | 636,064.48 | 216.6% | +366,836.65 | 0.00 | -42.4% |  |
| KSA Export Sales (Zero-Rated) | `Simple_Exp_Smoothing` | 368,542.18 | 591,262.34 | 217.6% | +368,542.18 | 120,468.81 | -43.0% |  |
| KSA Export Sales (Zero-Rated) | `Seasonal_Naive_Lag3` | 518,235.74 | 895,089.35 | 306.0% | +518,235.74 | 0.00 | -101.1% |  |
| KSA Export Sales (Zero-Rated) | `Holt_Linear_Trend` | 534,986.26 | 783,317.70 | 315.9% | +534,986.26 | 214,989.40 | -107.6% |  |
| KSA Export Sales (Zero-Rated) | `Holt_Damped_Trend` | 604,310.31 | 775,375.06 | 356.8% | +597,387.97 | 733,791.87 | -134.5% |  |
| UAE Domestic Net Sales | `Moving_Average_3M` | 871,813.85 | 1,397,033.77 | 69.5% | +2,047.35 | 640,014.12 | +43.6% | **YES** |
| UAE Domestic Net Sales | `Seasonal_Naive_Lag3` | 1,087,542.84 | 1,556,752.36 | 86.7% | -80,985.40 | 1,213,134.55 | +29.7% |  |
| UAE Domestic Net Sales | `Simple_Exp_Smoothing` | 1,216,755.92 | 1,717,832.16 | 97.0% | -70,869.34 | 443,326.34 | +21.3% |  |
| UAE Domestic Net Sales | `Holt_Linear_Trend` | 1,283,418.96 | 1,676,952.36 | 102.3% | +405,233.31 | 777,812.73 | +17.0% |  |
| UAE Domestic Net Sales | `Holt_Damped_Trend` | 1,290,788.10 | 1,717,078.59 | 102.9% | +406,525.55 | 748,754.02 | +16.5% |  |
| UAE Domestic Net Sales | `Holt_Winters_Additive_m4` | 1,408,284.20 | 1,801,951.66 | 112.3% | +309,568.91 | 484,347.50 | +8.9% |  |
| UAE Domestic Net Sales | `Naive_Last_Value` | 1,546,435.36 | 2,083,805.33 | 123.3% | +55,245.16 | 1,045,620.01 | +0.0% |  |
| Monthly Net Sales Revenue | `Seasonal_Naive_Lag3` | 937,244.55 | 1,369,061.99 | 65.8% | +437,250.35 | 1,213,134.55 | +44.5% | **YES** |
| Monthly Net Sales Revenue | `Moving_Average_3M` | 942,510.68 | 1,261,015.74 | 66.2% | +368,883.99 | 640,014.12 | +44.2% |  |
| Monthly Net Sales Revenue | `Simple_Exp_Smoothing` | 1,113,261.41 | 1,509,743.48 | 78.2% | +390,059.33 | 451,066.40 | +34.1% |  |
| Monthly Net Sales Revenue | `Holt_Damped_Trend` | 1,284,882.83 | 1,539,605.05 | 90.3% | +740,466.94 | 1,283,803.71 | +23.9% |  |
| Monthly Net Sales Revenue | `Holt_Winters_Additive_m4` | 1,398,083.47 | 1,645,103.45 | 98.2% | +828,580.52 | 1,426,787.69 | +17.2% |  |
| Monthly Net Sales Revenue | `Holt_Linear_Trend` | 1,525,385.46 | 1,710,811.45 | 107.2% | +1,014,801.50 | 1,843,627.17 | +9.7% |  |
| Monthly Net Sales Revenue | `Naive_Last_Value` | 1,689,150.65 | 2,165,743.16 | 118.7% | +312,918.15 | 1,045,620.01 | +0.0% |  |
| Total Steel Procurement | `Seasonal_Naive_Lag3` | 1,392,916.49 | 1,564,978.13 | 82.0% | -343,001.33 | 1,119,574.77 | +37.4% | **YES** |
| Total Steel Procurement | `Simple_Exp_Smoothing` | 1,410,340.00 | 1,745,393.42 | 83.0% | -292,316.39 | 1,160,930.51 | +36.6% |  |
| Total Steel Procurement | `Moving_Average_3M` | 1,441,187.27 | 1,724,266.26 | 84.9% | -142,319.49 | 1,284,987.85 | +35.3% |  |
| Total Steel Procurement | `Holt_Damped_Trend` | 1,639,870.63 | 1,827,586.14 | 96.6% | +105,252.47 | 1,198,663.12 | +26.3% |  |
| Total Steel Procurement | `Holt_Linear_Trend` | 1,731,388.88 | 1,885,294.27 | 102.0% | +313,667.80 | 1,430,490.69 | +22.2% |  |
| Total Steel Procurement | `Holt_Winters_Additive_m4` | 1,996,781.07 | 2,295,156.42 | 117.6% | +206,700.86 | 1,840,640.61 | +10.3% |  |
| Total Steel Procurement | `Naive_Last_Value` | 2,226,367.26 | 2,634,064.46 | 131.1% | -59,029.99 | 1,832,985.07 | +0.0% |  |
| Verified Operating Expenses | `Naive_Last_Value` | 20,707.02 | 23,754.30 | 33.2% | +3,652.34 | 61,160.06 | +0.0% | **YES** |
| Verified Operating Expenses | `Simple_Exp_Smoothing` | 21,020.92 | 24,327.76 | 33.7% | +3,966.24 | 59,887.78 | -1.5% |  |
| Verified Operating Expenses | `Holt_Damped_Trend` | 23,473.85 | 31,792.78 | 37.6% | +15,947.21 | 70,056.98 | -13.4% |  |
| Verified Operating Expenses | `Holt_Winters_Additive_m4` | 23,830.89 | 32,503.78 | 38.2% | +10,116.54 | 79,381.78 | -15.1% |  |
| Verified Operating Expenses | `Holt_Linear_Trend` | 26,067.89 | 36,335.46 | 41.8% | +18,918.40 | 71,814.78 | -25.9% |  |
| Verified Operating Expenses | `Moving_Average_3M` | 26,470.14 | 30,004.45 | 42.4% | +8,317.69 | 47,123.80 | -27.8% |  |
| Verified Operating Expenses | `Seasonal_Naive_Lag3` | 36,913.44 | 42,171.55 | 59.1% | +12,747.34 | 47,306.53 | -78.3% |  |

## 4. 3-Month & 6-Month Primary Forecasts (Option B Generalized AED)

| Target | Month | Horizon Tier | Point Forecast (AED) | 80% Interval (AED) | 95% Interval (AED) | 15d Partial Actual |
| :--- | :---: | :---: | ---: | :---: | :---: | ---: |
| Monthly Net Sales Revenue | `2026-09` | `3M_PRIMARY` | **1,047,266.36** | `[0 – 2,801,856]` | `[0 – 3,730,628]` | 1,327,480.83 |
| Monthly Net Sales Revenue | `2026-10` | `3M_PRIMARY` | **626,563.15** | `[0 – 2,564,571]` | `[0 – 3,590,433]` | — |
| Monthly Net Sales Revenue | `2026-11` | `3M_PRIMARY` | **1,157,334.83** | `[0 – 3,262,843]` | `[0 – 4,377,369]` | — |
| Monthly Net Sales Revenue | `2026-12` | `6M_PRIMARY` | **1,047,266.36** | `[0 – 3,307,897]` | `[0 – 4,504,536]` | — |
| Monthly Net Sales Revenue | `2027-01` | `6M_PRIMARY` | **626,563.15** | `[0 – 3,032,336]` | `[0 – 4,305,803]` | — |
| Monthly Net Sales Revenue | `2027-02` | `6M_PRIMARY` | **1,157,334.83** | `[0 – 3,699,977]` | `[0 – 5,045,895]` | — |
| UAE Domestic Net Sales | `2026-09` | `3M_PRIMARY` | **943,721.45** | `[0 – 2,734,160]` | `[0 – 3,681,908]` | 1,327,480.83 |
| UAE Domestic Net Sales | `2026-10` | `3M_PRIMARY` | **943,721.45** | `[0 – 2,921,325]` | `[0 – 3,968,147]` | — |
| UAE Domestic Net Sales | `2026-11` | `3M_PRIMARY` | **943,721.45** | `[0 – 3,092,248]` | `[0 – 4,229,545]` | — |
| UAE Domestic Net Sales | `2026-12` | `6M_PRIMARY` | **943,721.45** | `[0 – 3,250,540]` | `[0 – 4,471,628]` | — |
| UAE Domestic Net Sales | `2027-01` | `6M_PRIMARY` | **943,721.45** | `[0 – 3,398,647]` | `[0 – 4,698,133]` | — |
| UAE Domestic Net Sales | `2027-02` | `6M_PRIMARY` | **943,721.45** | `[0 – 3,538,313]` | `[0 – 4,911,730]` | — |
| KSA Export Sales (Zero-Rated) | `2026-09` | `3M_PRIMARY` | **0.00** | `[0 – 0]` | `[0 – 0]` | 0.00 |
| KSA Export Sales (Zero-Rated) | `2026-10` | `3M_PRIMARY` | **0.00** | `[0 – 0]` | `[0 – 0]` | — |
| KSA Export Sales (Zero-Rated) | `2026-11` | `3M_PRIMARY` | **0.00** | `[0 – 0]` | `[0 – 0]` | — |
| KSA Export Sales (Zero-Rated) | `2026-12` | `6M_PRIMARY` | **0.00** | `[0 – 0]` | `[0 – 0]` | — |
| KSA Export Sales (Zero-Rated) | `2027-01` | `6M_PRIMARY` | **0.00** | `[0 – 0]` | `[0 – 0]` | — |
| KSA Export Sales (Zero-Rated) | `2027-02` | `6M_PRIMARY` | **0.00** | `[0 – 0]` | `[0 – 0]` | — |
| Total Steel Procurement | `2026-09` | `3M_PRIMARY` | **4,610,642.95** | `[2,604,967 – 6,616,319]` | `[1,543,286 – 7,678,000]` | 1,493,850.70 |
| Total Steel Procurement | `2026-10` | `3M_PRIMARY` | **1,414,894.69** | `[0 – 3,630,236]` | `[0 – 4,802,901]` | — |
| Total Steel Procurement | `2026-11` | `3M_PRIMARY` | **1,459,292.17** | `[0 – 3,866,103]` | `[0 – 5,140,121]` | — |
| Total Steel Procurement | `2026-12` | `6M_PRIMARY` | **4,610,642.95** | `[2,026,510 – 7,194,776]` | `[658,630 – 8,562,656]` | — |
| Total Steel Procurement | `2027-01` | `6M_PRIMARY` | **1,414,894.69** | `[0 – 4,164,939]` | `[0 – 5,620,643]` | — |
| Total Steel Procurement | `2027-02` | `6M_PRIMARY` | **1,459,292.17** | `[0 – 4,365,793]` | `[0 – 5,904,315]` | — |
| Verified Operating Expenses | `2026-09` | `3M_PRIMARY` | **22,407.70** | `[0 – 52,851]` | `[0 – 68,966]` | 0.00 |
| Verified Operating Expenses | `2026-10` | `3M_PRIMARY` | **22,407.70** | `[0 – 56,034]` | `[0 – 73,833]` | — |
| Verified Operating Expenses | `2026-11` | `3M_PRIMARY` | **22,407.70** | `[0 – 58,940]` | `[0 – 78,278]` | — |
| Verified Operating Expenses | `2026-12` | `6M_PRIMARY` | **22,407.70** | `[0 – 61,631]` | `[0 – 82,394]` | — |
| Verified Operating Expenses | `2027-01` | `6M_PRIMARY` | **22,407.70** | `[0 – 64,150]` | `[0 – 86,245]` | — |
| Verified Operating Expenses | `2027-02` | `6M_PRIMARY` | **22,407.70** | `[0 – 66,525]` | `[0 – 89,877]` | — |

## 5. Key Analytical Findings & Limitations

- **Smoothing & Level Models Beat Unconstrained Trend Extrapolation on Lumpy B2B Steel Series:** Because wholesale steel revenue (`March 2026 = AED 4.31M` vs `April 2026 = AED 56.5k`) and overseas mill shipments arrive in discrete bulk waves, trailing moving-average / exponential-smoothing / damped models significantly reduce out-of-sample error compared to raw `Naive_Last_Value` and avoid runaway linear overshoots.
- **September 2026 Out-of-Sample Pace Validation:** For `2026-09`, observed 15-day partial net revenue (`AED 1,327,480.83` Option B) has already reached/exceeded the full-month statistical point forecast midway through the month—indicating strong early-September order velocity while sitting comfortably inside the 80% upper prediction band.
- **Horizon Limitation:** `3-Month` (`2026-09`–`2026-11`) and `6-Month` (`2026-09`–`2027-02`) forecasts are the primary planning horizons. Rows `7–12` in `financial_forecasts_3m_6m_12m.csv` are explicitly flagged `12M_ILLUSTRATIVE_WIDE_BAND` because `16` complete historical months cannot capture full multi-year steel price cycles or annual seasonality.
