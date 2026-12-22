# Fraser River at Hope: water quality, 2000-2026

A Python analysis of 26 years of water-quality monitoring data from the Fraser River at Hope, BC (28,666 measurements from 506 sampling dates). It asks two questions: how does the spring freshet change the river's water quality, and how often is the river warm enough to stress migrating salmon?

**Notebook:** [fraser_water_quality.ipynb](fraser_water_quality.ipynb)

## Key findings
- **Spring freshet:** median turbidity rises about 16 times, from about 4 NTU in January to 63 NTU in May, while conductance falls from 156 to 101 µS/cm as low-mineral snowmelt dilutes the river.
- **Phosphorus travels with sediment:** total phosphorus peaks in May (median 0.24 mg/L) and tracks turbidity closely (Spearman correlation 0.91, 483 samples).
- **Warmer summers:** 73% of July-August samples reached 18 °C or more in 2013-2026, compared with 38% in 2000-2012. Summer sampling is sparse after 2016, so this suggests warming but does not prove a trend.

![Turbidity by month](fig2_turbidity.png)
![Warmest summer reading each year](fig6_summer_max_temperature.png)

## Files
- `fraser_water_quality.ipynb`: the original analysis, coded with Claude's help. I chose the question and wrote the findings.
- `fraser_water_quality_simple.py`: my own rewrite of the notebook as a plain Python script, written by me with AI as a tutor and checked to match the notebook's results. Run it with `python fraser_water_quality_simple.py`.

## Tools
Python, pandas, matplotlib, Google Colab.

## Data
Environment and Climate Change Canada and the BC Ministry of Environment, *Fraser River Long-term Water Quality Monitoring Data*, station BC08MF0001. Open Government Licence - Canada.
