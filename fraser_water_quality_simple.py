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
