# The Place — Multi-Location Sales Platform

Quantity-based hourly reports and location comparison for **The Place** restaurants.

## Pages (sidebar)

| Page | Purpose |
|------|---------|
| **Dashboard** | Compare quantity sold across locations, hourly patterns, top products |
| **Report** | Filter by location / month / day → hourly product quantity table → Excel |
| **Data Upload** | Upload raw Excel per location, clean names & times, save, download cleaned data |

## Key points

- Reports use **quantity sold (AdjQty)**, not amount
- Supports many locations (upload one file per location)
- Time rule: 12:00 AM – 6:59 AM → +12 hours
- Product names cleaned (spacing + casing)
- Downloads on Data Upload and Report pages

## Run locally (Windows / VS Code)

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

If activation is blocked:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
.\venv\Scripts\Activate.ps1
```

## Streamlit Cloud

1. Push this folder to GitHub (main file: **app.py**).
2. Deploy at [share.streamlit.io](https://share.streamlit.io).
3. Large files (~50 MB) may disconnect on free Cloud — upload one location or a smaller range if that happens.

## Workflow

1. **Data Upload** — Abeokuta / Ikeja / VI… one by one → name → Process & save  
2. **Report** — locations, months, day filter → download quantity report  
3. **Dashboard** — compare locations  

## Structure

```
the_place_report_app/
├── app.py
├── pages/
│   ├── 1_Dashboard.py
│   ├── 2_Report.py
│   └── 3_Data_Upload.py
├── utils/
│   ├── data.py
│   └── report.py
├── assets/logo.jpg
├── data/                  (saved locations — local runs)
├── .streamlit/config.toml
└── requirements.txt
```
