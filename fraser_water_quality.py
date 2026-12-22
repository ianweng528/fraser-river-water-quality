"""
# Fraser River at Hope: water quality, 2000-2026

This project analyzes 26 years of water-quality monitoring data from the Fraser River at Hope, BC, the river's main monitoring station upstream of the Lower Mainland. Using Python (pandas and matplotlib), I filtered 28,666 measurements from 506 sampling dates to answer two questions: how does the spring freshet change the river's water quality, and how often is the river warm enough to stress migrating salmon? The analysis looks at turbidity, specific conductance, total phosphorus and water temperature, then explains the patterns using hydrology and watershed processes from McGill's ENVR 201. It also notes the limits of the data, including reduced sampling after 2017.

**Data:** Environment and Climate Change Canada and the BC Ministry of Environment, *Fraser River Long-term Water Quality Monitoring Data*, station BC08MF0001 (Open Government Licence - Canada).

**To run:** `python fraser_water_quality.py`, or in Google Colab upload the file and run `!python fraser_water_quality.py`. The data downloads automatically (about 57 MB) and the six figures are saved as PNG files.
"""

from pathlib import Path
import calendar

import matplotlib.pyplot as plt
import pandas as pd

URL = "https://data-donnees.az.ec.gc.ca/api/file?path=/substances/monitor/national-long-term-water-quality-monitoring-data/fraser-river-long-term-water-quality-monitoring-data/Water-Qual-Eau-Fraser-2000-present.csv"
STATION = "BC08MF0001"
VALUE = "VALUE_VALEUR"
TEMPERATURE = "TEMPERATURE (WATER)"
THRESHOLD = 18
MONTHS = list(calendar.month_abbr)[1:]
SEASONAL = {
    "TURBIDITY": ("Turbidity (NTU)", "fig2_turbidity.png"),
    "SPECIFIC CONDUCTANCE": ("Specific conductance (µS/cm)", "fig3_conductance.png"),
    "PHOSPHORUS TOTAL": ("Total phosphorus (mg/L)", "fig4_phosphorus.png"),
}


def load_data(source=URL):
    """Read only the required columns and retain the Hope station."""
    columns = ["SITE_NO", "DATE_TIME_HEURE", "VARIABLE", VALUE, "FLAG_MARQUEUR"]
    data = pd.read_csv(source, usecols=columns, encoding="utf-8-sig", low_memory=False)
    hope = data.loc[data["SITE_NO"].eq(STATION)].copy()
    hope["date"] = pd.to_datetime(hope["DATE_TIME_HEURE"])
    return hope.assign(month=hope.date.dt.month, year=hope.date.dt.year)


def finish_plot(fig, ax, filename, title, xlabel, ylabel, output_dir):
    ax.set(title=title, xlabel=xlabel, ylabel=ylabel)
    fig.savefig(output_dir / filename, dpi=200, bbox_inches="tight")
    plt.show()
    plt.close(fig)


def salmon_threshold(ax):
    ax.axhline(THRESHOLD, color="red", linestyle="--",
               label="18 °C: stress for migrating salmon")
    ax.legend()


def plot_temperature(temp, output_dir):
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.scatter(temp.date, temp[VALUE], s=10)
    salmon_threshold(ax)
    finish_plot(fig, ax, "fig1_temperature.png",
                "Fraser River at Hope: water temperature, 2000-2026",
                "Date", "Water temperature (°C)", output_dir)


def plot_seasonal(groups, output_dir):
    for variable, (label, filename) in SEASONAL.items():
        data = groups.get_group(variable)
        monthly = data.groupby("month")[VALUE]
        print(f"{variable} - median by month ({len(data)} samples)")
        print(monthly.median().round(3).to_string())
        boxes = monthly.agg(list).reindex(range(1, 13))
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.boxplot([v if isinstance(v, list) else [] for v in boxes], showfliers=False)
        ax.set_xticks(range(1, 13), MONTHS)
        name = label.split(" (")[0].lower()
        finish_plot(fig, ax, filename,
                    f"Fraser River at Hope: {name} by month, 2000-2026",
                    "Month", label, output_dir)



def main(source=URL, output_dir="."):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    hope = load_data(source)
    print(f"{len(hope)} measurements from {hope.date.nunique()} sampling dates, "
          f"{hope.date.min().date()} to {hope.date.max().date()}")
    groups = hope.groupby("VARIABLE", sort=False)
    temp = groups.get_group(TEMPERATURE)
    plot_temperature(temp, output_dir)
    plot_seasonal(groups, output_dir)


if __name__ == "__main__":
    main()
