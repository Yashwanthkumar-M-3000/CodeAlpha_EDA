# CodeAlpha Data Analytics Internship - Task 2: Exploratory Data Analysis
# M. Yashwanthkumar, II Year ECE, Sasurie College of Engineering
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

sns.set_theme(style="whitegrid")

def save(name):
    plt.tight_layout()
    plt.savefig(name, dpi=130)
    plt.show()
    plt.close()

# %% Questions
# 1. What does the data contain and what is wrong with it?
# 2. Which crops use the most land?
# 3. Which states grow the most rice and wheat?
# 4. Has rice yield improved over the years?
# 5. Does more area always mean more production?
# 6. Is rice yield different between Kharif and Rabi, and is Tamil Nadu higher than the rest?

# %% 1. Load and explore structure
df = pd.read_csv("crop_production.csv")
print("Shape:", df.shape)
print(df.head())
print(df.dtypes)
print(df.describe())
print("Missing values:\n", df.isna().sum())
print("Duplicate rows:", df.duplicated().sum())
print("Season labels before cleaning:", df.Season.unique().tolist())

# %% 2. Data issues and cleaning
for col in ["State_Name", "District_Name", "Season", "Crop"]:
    df[col] = df[col].str.strip()
print("Rows with zero production:", (df.Production == 0).sum())

coverage = df.groupby("Crop_Year").agg(states=("State_Name", "nunique"), rows=("Crop", "size"))
print(coverage)

totals = ["Total foodgrain", "Pulses total", "Oilseeds total"]
print("Summary rows that would be double counted:", df.Crop.isin(totals).sum())

clean = df.dropna(subset=["Production"])
clean = clean[~clean.Crop.isin(totals) & (clean.Crop_Year <= 2013)].copy()  # 2014-15 are incomplete
clean["Yield"] = clean.Production / clean.Area  # tonnes per hectare
print("Rows after cleaning:", len(clean))

plt.figure(figsize=(9, 4.5))
plt.bar(coverage.index, coverage.states, color="#4c72b0")
plt.title("States / UTs reporting in each year")
plt.ylabel("Count")
plt.xticks(coverage.index, rotation=45)
save("1_data_coverage.png")

print("Total 'production' by crop (mixed units):")
print(clean.groupby("Crop").Production.sum().nlargest(5))

# %% 3. Which crops use the most land?
area = clean.groupby("Crop").Area.sum().nlargest(10) / 1e6
print(area.round(1))
print("Share of rice and wheat in total area (%):",
      round(clean[clean.Crop.isin(["Rice", "Wheat"])].Area.sum() / clean.Area.sum() * 100, 1))
plt.figure(figsize=(9, 5))
sns.barplot(x=area.values, y=area.index, color="#55a868")
plt.title("Top 10 crops by cultivated area, 1997-2013")
plt.xlabel("Million hectares (sum of all years)")
plt.ylabel("")
save("2_top_crops_area.png")

# %% 4. Which states grow the most rice and wheat?
rw = clean[clean.Crop.isin(["Rice", "Wheat"])]
top = rw.pivot_table(index="State_Name", columns="Crop", values="Production", aggfunc="sum", fill_value=0)
top = top.loc[top.sum(axis=1).nlargest(10).index] / 1e6
print(top.round(1))
top.plot(kind="barh", stacked=True, figsize=(9, 5))
plt.gca().invert_yaxis()
plt.title("Top 10 states: rice + wheat production, 1997-2013")
plt.xlabel("Million tonnes (sum of all years)")
plt.ylabel("")
save("3_top_states.png")

# %% 5. Anomalies in rice yield
rice = clean[clean.Crop == "Rice"].copy()
q1, q3 = rice.Yield.quantile([0.25, 0.75])
print("IQR outliers:", ((rice.Yield > q3 + 1.5 * (q3 - q1))).sum())
bad = rice[rice.Yield > 10]
print("Rows above 10 t/ha (treated as suspicious):", len(bad))
print(bad[["State_Name", "District_Name", "Crop_Year", "Area", "Production", "Yield"]])
rice = rice[rice.Yield <= 10]

def weighted_yield(data, keys):
    g = data.groupby(keys)[["Area", "Production"]].sum()
    return g.Production / g.Area

yearly = weighted_yield(rice, "Crop_Year")
print(yearly.round(2))
plt.figure(figsize=(9, 4.5))
plt.plot(yearly.index, yearly.values, marker="o")
plt.title("Rice yield in India (reporting districts)")
plt.ylabel("Tonnes per hectare")
save("4_rice_yield_trend.png")

# %% 6. Does more area mean more production?
print("Correlation, all crops together:", round(clean.Area.corr(clean.Production), 3))
print("Correlation, rice only:", round(rice.Area.corr(rice.Production), 3))
plt.figure(figsize=(7, 5))
plt.scatter(rice.Area, rice.Production, s=6, alpha=0.3)
plt.title("Rice: area vs production (district records)")
plt.xlabel("Area (hectares)")
plt.ylabel("Production (tonnes)")
save("5_area_vs_production.png")

# %% 7. Hypothesis tests (significance level 0.05)
district = ["State_Name", "District_Name"]

# H1: district rice yield is different in 2009-13 compared with 1997-2001
early = weighted_yield(rice[rice.Crop_Year <= 2001], district)
late = weighted_yield(rice[rice.Crop_Year >= 2009], district)
pair = pd.concat([early, late], axis=1, keys=["early", "late"]).dropna()
p1 = stats.wilcoxon(pair.early, pair.late).pvalue
print(f"H1: districts={len(pair)}, median {pair.early.median():.2f} -> {pair.late.median():.2f}, "
      f"improved in {(pair.late > pair.early).mean() * 100:.0f}% of districts, p={p1:.2g}")

# H2: Kharif and Rabi yields differ (same district, same year)
s = rice[rice.Season.isin(["Kharif", "Rabi"])].pivot_table(
    index=district + ["Crop_Year"], columns="Season", values="Yield").dropna()
p2 = stats.wilcoxon(s.Kharif, s.Rabi).pvalue
print(f"H2: pairs={len(s)}, median Kharif {s.Kharif.median():.2f}, Rabi {s.Rabi.median():.2f}, "
      f"Rabi higher in {(s.Rabi > s.Kharif).mean() * 100:.0f}% of pairs, median gap {(s.Rabi - s.Kharif).median():.2f} t/ha, p={p2:.2g}")

# H3: Tamil Nadu districts have a different rice yield from other districts
dy = weighted_yield(rice, district)
is_tn = dy.index.get_level_values(0) == "Tamil Nadu"
p3 = stats.mannwhitneyu(dy[is_tn], dy[~is_tn]).pvalue
print(f"H3: TN districts={is_tn.sum()}, others={(~is_tn).sum()}, "
      f"median {dy[is_tn].median():.2f} vs {dy[~is_tn].median():.2f}, p={p3:.2g}")

plt.figure(figsize=(7, 5))
sns.boxplot(x=["Tamil Nadu" if t else "Other states" for t in is_tn], y=dy.values)
plt.title("District rice yield, 1997-2013")
plt.ylabel("Tonnes per hectare")
save("6_tamilnadu_vs_others.png")

# %% 8. Tamil Nadu closer look
tn = clean[clean.State_Name == "Tamil Nadu"]
print("Tamil Nadu, top crops by area (million ha):")
print((tn.groupby("Crop").Area.sum().nlargest(5) / 1e6).round(2))
