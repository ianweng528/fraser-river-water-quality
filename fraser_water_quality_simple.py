"""
# Fraser River at Hope: water quality, 2000-2026

This project analyzes 26 years of water-quality monitoring data from the Fraser River at Hope, BC, the river's main monitoring station upstream of the Lower Mainland. Using Python (pandas and matplotlib), I filtered 28,666 measurements from 506 sampling dates to answer two questions: how does the spring freshet change the river's water quality, and how often is the river warm enough to stress migrating salmon? The analysis looks at turbidity, specific conductance, total phosphorus and water temperature, then explains the patterns using hydrology and watershed processes from McGill's ENVR 201. It also notes the limits of the data, including reduced sampling after 2017.

**Data:** Environment and Climate Change Canada and the BC Ministry of Environment, *Fraser River Long-term Water Quality Monitoring Data*, station BC08MF0001 (Open Government Licence - Canada).

To run: python fraser_water_quality_simple.py. The data downloads automatically (about 57 MB).

## 1. Load the data
The file holds every station in the Fraser basin, one row per measurement. Keep only the Hope station and add date and month columns.
"""

import pandas as pd
import matplotlib.pyplot as plt

URL = "https://data-donnees.az.ec.gc.ca/api/file?path=/substances/monitor/national-long-term-water-quality-monitoring-data/fraser-river-long-term-water-quality-monitoring-data/Water-Qual-Eau-Fraser-2000-present.csv"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

columns = ["SITE_NO", "DATE_TIME_HEURE", "VARIABLE", "VALUE_VALEUR", "FLAG_MARQUEUR"]
df = pd.read_csv(URL, usecols=columns, encoding="utf-8-sig", low_memory=False)

hope = df[df["SITE_NO"] == "BC08MF0001"].copy()
hope["date"] = pd.to_datetime(hope["DATE_TIME_HEURE"])
hope["month"] = hope["date"].dt.month
hope["year"] = hope["date"].dt.year

print(len(hope), "measurements from", hope["date"].nunique(), "sampling dates,",
      hope["date"].min().date(), "to", hope["date"].max().date())

def get(variable):
    """Return all Hope measurements of one variable."""
    return hope[hope["VARIABLE"] == variable]

"""## 2. Water temperature over time
Each dot is one sample. The red line marks 18 °C, the temperature at which migrating sockeye salmon begin to show thermal stress.
"""

temp = get("TEMPERATURE (WATER)")

plt.figure(figsize=(10, 4))
plt.scatter(temp["date"], temp["VALUE_VALEUR"], s=10)
plt.axhline(18, color="red", linestyle="--", label="18 °C: stress for migrating salmon")
plt.title("Fraser River at Hope: water temperature, 2000-2026")
plt.xlabel("Date")
plt.ylabel("Water temperature (°C)")
plt.legend()
plt.savefig("fig1_temperature.png", dpi=200, bbox_inches="tight")
plt.show()
plt.close()

"""## 3. Seasonal patterns: the spring freshet
Snowmelt in spring sharply raises river flow. One function draws a monthly box plot for any variable (orange line = median, box = middle half of samples).
- **Turbidity** (NTU) measures how cloudy the water is.
- **Specific conductance** (µS/cm) measures dissolved salts. Snowmelt is low in minerals, so it dilutes the river.
- **Total phosphorus** (mg/L) is a nutrient that binds to sediment.
"""

def monthly_boxplot(variable, label, filename):
    data = get(variable)
    print(variable, "- median by month (", len(data), "samples )")
    print(data.groupby("month")["VALUE_VALEUR"].median().round(3).to_string())

    boxes = [data[data["month"] == m]["VALUE_VALEUR"] for m in range(1, 13)]
    plt.figure(figsize=(10, 4))
    plt.boxplot(boxes, showfliers=False)
    plt.xticks(range(1, 13), MONTHS)
    plt.title("Fraser River at Hope: " + label.split(" (")[0].lower() + " by month, 2000-2026")
    plt.xlabel("Month")
    plt.ylabel(label)
    plt.savefig(filename, dpi=200, bbox_inches="tight")
    plt.show()
    plt.close()

monthly_boxplot("TURBIDITY", "Turbidity (NTU)", "fig2_turbidity.png")
monthly_boxplot("SPECIFIC CONDUCTANCE", "Specific conductance (µS/cm)", "fig3_conductance.png")
monthly_boxplot("PHOSPHORUS TOTAL", "Total phosphorus (mg/L)", "fig4_phosphorus.png")

"""## 4. Does phosphorus travel with sediment?
A pivot table turns the data into one row per sampling date with one column per variable, so turbidity and phosphorus from the same water sample can be compared. Both axes use a log scale because values span two orders of magnitude.
"""

selected = hope[hope["VARIABLE"].isin(["TURBIDITY", "PHOSPHORUS TOTAL"])]
wide = selected.pivot_table(index="date", columns="VARIABLE", values="VALUE_VALEUR")
pair = wide[["TURBIDITY", "PHOSPHORUS TOTAL"]].dropna()

r = pair["TURBIDITY"].corr(pair["PHOSPHORUS TOTAL"], method="spearman")
print("Samples with both measurements:", len(pair))
print("Spearman correlation:", round(r, 2))

plt.figure(figsize=(6, 5))
plt.scatter(pair["TURBIDITY"], pair["PHOSPHORUS TOTAL"], s=10)
plt.xscale("log")
plt.yscale("log")
plt.title("Fraser River at Hope: total phosphorus vs turbidity")
plt.xlabel("Turbidity (NTU)")
plt.ylabel("Total phosphorus (mg/L)")
plt.savefig("fig5_phosphorus_vs_turbidity.png", dpi=200, bbox_inches="tight")
plt.show()
plt.close()

"""## 5. How warm do summers get?
Sockeye salmon migrate up the Fraser past Hope in July and August. This keeps only July-August samples, finds the warmest reading each year, and compares how often samples reached 18 °C in 2000-2012 and 2013-2026.
"""

summer = temp[temp["month"].isin([7, 8])].copy()
summer["warm"] = summer["VALUE_VALEUR"] >= 18

for name, period in [("2000-2012", summer[summer["year"] <= 2012]),
                     ("2013-2026", summer[summer["year"] >= 2013])]:
    print(name + ":", period["warm"].sum(), "of", len(period), "summer samples were 18 °C or warmer (",
          round(period["warm"].mean() * 100), "% )")

by_year = summer.groupby("year")["VALUE_VALEUR"].max()

plt.figure(figsize=(10, 4))
plt.bar(by_year.index, by_year.values)
plt.axhline(18, color="red", linestyle="--", label="18 °C: stress for migrating salmon")
plt.title("Fraser River at Hope: warmest July-August reading each year")
plt.xlabel("Year")
plt.ylabel("Water temperature (°C)")
plt.ylim(10, 23)
plt.legend()
plt.savefig("fig6_summer_max_temperature.png", dpi=200, bbox_inches="tight")
plt.show()
plt.close()

"""## 6. Data checks
How many temperature samples were taken each year (all year and July-August only), and how many values in this analysis were flagged "<" (below the lab's detection limit).
"""

counts = pd.DataFrame({
    "all samples": temp.groupby("year").size(),
    "Jul-Aug samples": summer.groupby("year").size(),
}).fillna(0).astype(int)
print(counts.to_string())

print()
for v in ["TURBIDITY", "SPECIFIC CONDUCTANCE", "PHOSPHORUS TOTAL", "TEMPERATURE (WATER)"]:
    rows = get(v)
    print(v, "- below detection limit:", (rows["FLAG_MARQUEUR"] == "<").sum(), "of", len(rows))

"""## Findings

**1. Spring freshet.** Median turbidity rises from about 4 NTU in January to 63 NTU in May, about 16 times higher, while median conductance falls from a winter high of 156 µS/cm (February) to 101 µS/cm in June. Spring snowmelt sharply raises river flow, which erodes banks and carries sediment into the Fraser River, while the low-mineral meltwater dilutes dissolved ions, resulting in higher turbidity and lower conductance.

**2. Phosphorus travels with sediment.** Median total phosphorus peaks in May at 0.24 mg/L and is strongly correlated with turbidity (Spearman correlation of 0.91 across 483 samples). This is likely because phosphorus binds to soil and sediment particles carried by the river, which suggests that turbidity, which is cheap to measure continuously, could serve as a useful indicator of phosphorus levels in water quality monitoring.

**3. Rising summer temperatures and salmon health.** 73% of July and August samples (24 of 33) reached or exceeded 18 °C between 2013 and 2026, compared with 38% (21 of 56) between 2000 and 2012. Climate warming, reduced snowpack and lower summer river flows may contribute to higher water temperatures, increasing thermal stress on migrating sockeye salmon and potentially reducing their migration success.

**Limitations.** Temperature was sampled 18-29 times a year from 2000 to 2016 (12 in 2007), but only 3-14 times a year from 2017 on, with just 1-2 summer samples a year after 2016 and none in summer 2020 (likely due to COVID-19). Finding 3 therefore suggests warming but does not prove a trend, since the result could partly depend on which days were sampled. Only 1 of the 1,978 values used was below the lab's detection limit, so detection limits do not affect these results.
"""