# The Place — Multi-Location Sales Platform

Quantity-based hourly reports and location comparison for **The Place** restaurants.

## Pre-loaded data

**14 locations · ~3.29 million rows** are already embedded as parquet files in `data/`:

AA Abuja · Abeokuta · Ademola Lagos · Akowonjo · Alausa · Aminu Kano · Aviation · egbeda · Gwarimpa · Ikota · Ikotun · Ikoyi plaza · Kubwa · Yaba

Open the app and the Dashboard / Report pages work immediately — no upload required.

## Pages (sidebar)

| Page | Purpose |
|------|---------|
| **Dashboard** | Compare quantity sold across locations, hourly patterns, top products |
| **Report** | Filter by location / month / day → hourly product quantity table → Excel |
| **Data Upload** | See pre-loaded locations; upload extra raw Excel if needed |

## Key points

- Reports use **quantity sold (AdjQty)**, not amount
- Time rule: 12:00 AM – 6:59 AM → +12 hours
- Product names cleaned (spacing + casing)
- Half Portion → qty/2 · Large Portion → qty×1.5

## Run locally

```bash
python -m venv venv
source venv/bin/activate   # Windows: .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Streamlit Cloud

1. Push this folder to GitHub (main file: **app.py**).
2. Deploy at [share.streamlit.io](https://share.streamlit.io).
3. Data is already inside the repo — no large Excel uploads needed.

## Structure

```
the_place_report_app/
├── app.py                 # Dashboard (home)
├── pages/
│   ├── 1_Report.py
│   └── 2_Data_Upload.py
├── utils/
│   ├── data.py
│   ├── report.py
│   └── ui.py
├── assets/logo.jpg
├── data/                  # Pre-loaded location parquets (~24 MB)
├── .streamlit/config.toml
└── requirements.txt
```
