# CodeAlpha_EDA

**CodeAlpha Data Analytics Internship - Task 2: Exploratory Data Analysis**
M. Yashwanthkumar | II Year ECE, Sasurie College of Engineering

## Objective
Explore district-level crop data of India, find patterns and data problems, and test a few hypotheses.

## Dataset
[Crop Production in India](https://www.kaggle.com/abhinand05/crop-production-in-india) (Kaggle): 246,091 records, 7 columns (state, district, year, season, crop, area, production), 1997 to 2015.

## Questions asked
1. What does the data contain and what is wrong with it?
2. Which crops use the most land?
3. Which states grow the most rice and wheat?
4. Has rice yield improved over the years?
5. Does more area always mean more production?
6. Is rice yield different between Kharif and Rabi, and is Tamil Nadu higher than other states?

## Data problems found and what I did
| Problem | Action |
|---|---|
| 3,730 missing production values | Removed those rows |
| Extra spaces in text values such as season | Trimmed |
| "Total foodgrain", "Pulses total", "Oilseeds total" rows (880) | Removed to avoid double counting |
| 2014 and 2015 incomplete | Analysed 1997 to 2013 |
| Number of reporting states changes by year | Compared the same districts when testing change over time |
| Coconut production is in a different unit from most crops | Did not add up production across all crops |
| 3,523 zero production values | Kept, but they need checking at source |
| 7 rice records above 10 t/ha (one is 223.7 t/ha) | Treated as suspicious and removed from rice analysis |

## Findings
- Rice and wheat take 42.4% of the recorded cultivated area.
- Uttar Pradesh leads in rice and wheat combined; West Bengal leads in rice alone.
- Rice yield went from 2.14 t/ha in 1997 to 2.54 t/ha in 2013, with ups and downs (lowest in 2002).
- Area and production have a correlation of 0.87 for rice but only 0.05 for all crops together, because crops and units differ.

## Hypothesis tests (significance level 0.05)
| Test | Result | Meaning |
|---|---|---|
| District rice yield, 1997-2001 vs 2009-2013 (Wilcoxon, 496 districts) | Median 1.66 to 2.10 t/ha, p < 0.001 | Yield improved in 83% of districts |
| Kharif vs Rabi rice yield (Wilcoxon, 723 district-years) | Median gap 0.12 t/ha, Rabi higher in 60%, p < 0.001 | Statistically significant but a small difference |
| Tamil Nadu vs other states (Mann-Whitney) | Median 3.54 vs 1.69 t/ha, p < 0.001 | Tamil Nadu districts have clearly higher rice yield |

## Charts
![Coverage](1_data_coverage.png)
![Top crops](2_top_crops_area.png)
![Top states](3_top_states.png)
![Yield trend](4_rice_yield_trend.png)
![Area vs production](5_area_vs_production.png)
![Tamil Nadu](6_tamilnadu_vs_others.png)

## Limitations
The data ends in 2015 and does not describe farming today. It has no rainfall, irrigation or fertiliser columns, so the tests show differences but not their causes. Records from the same district are related to each other, so p-values should be read with caution.

## Tools
Python, Pandas, Matplotlib, Seaborn, SciPy

## How to run
```
pip install -r requirements.txt
python eda.py
```
