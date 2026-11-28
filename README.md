# Road Accident Analysis (Thailand, 2024)

Team project (4 members): clean road-accident records with **Python (Pandas)** and visualise them in a **3-page Power BI dashboard**.

## Pipeline

```
raw accident records (.xlsx, provided by course instructor)
        │  clean_accident_data.py  (Pandas)
        ▼
accident_province_summary.xlsx  ──►  Power BI Desktop (3-page dashboard)
  ├─ สรุปจังหวัด            (by province)
  ├─ สรุปจังหวัด+สาเหตุ     (by province x presumed cause)
  └─ สรุปจังหวัด+ประเภทรถ   (by province x vehicle type)
```

## Cleaning steps (`clean_accident_data.py`)
1. Normalise Thai column names (the same character can be stored in two Unicode forms).
2. Fill missing numeric values (casualties, vehicle counts) with `0`; fill missing province / cause with "unknown".
3. Group with `groupby().agg()` into the three summary tables above.
4. Sanity checks: incident and death totals must match across tables; warn if a vehicle column is all zero.

```bash
pip install -r requirements.txt
python clean_accident_data.py --input "accident 2024.xlsx" --sheet Sheet1 --output accident_province_summary.xlsx
```

To reproduce the numbers below from the summary file: `python analyze_summary.py`.

The raw file is not included in this repo; `data/accident_province_summary.xlsx` is the cleaned output used by the dashboard.

## Key findings (from the summary tables)
| Metric | Value |
|---|---|
| Accidents | 19,390 |
| Deaths | 2,347 |
| Injured | 16,603 (2,469 severe, 14,134 minor) |

- **Bangkok has the most accidents** (2,492, 12.9% of all) and injuries (1,574) but only 42 deaths. Chon Buri is second in accidents (1,220). The highest death counts are Chanthaburi (84) and Surat Thani (82).
- **Speeding** is the presumed cause of 68.8% of accidents and 63.5% of deaths. "Vehicle/person/animal cutting in closely" is 6.6% of accidents but 12.1% of deaths.
- **Vehicles involved:** 4-wheel pickup trucks (10,225), passenger cars (8,204) and motorcycles (4,217) are the largest groups, about 1.5 vehicles per accident.

## Dashboard (Power BI)
1. **Province overview**: KPI cards, accidents / deaths / injuries by province, province slicer.
2. **Causes**: accidents and deaths by presumed cause, filtered by province.
3. **Vehicles**: vehicles involved by type, vehicle mix by province.

Open `dashboard/road_accident_dashboard.pbix` in Power BI Desktop (Windows) to explore it interactively.

| Page 1: Overview | Page 2: Causes | Page 3: Vehicles |
|---|---|---|
| ![Overview](dashboard/page1_overview.png) | ![Causes](dashboard/page2_causes.png) | ![Vehicles](dashboard/page3_vehicles.png) |

## My contribution
- Cleaned and grouped the data using Python.
- Helped analyze accident statistics and prepare visualizations.

## Project presentation
[Project presentation (PDF)](presentation.pdf)

## Limitations
- Vehicle counts exist only per province, so vehicle type cannot be broken down by cause with these tables.
- Data source: TODO (add dataset name / publisher / licence).
