<<<<<<< HEAD
# The Place — Multi-Location Sales Platform

Quantity-based hourly reports and location comparison for **The Place** restaurants.

## Pages (sidebar order)

| Page | Purpose |
|------|---------|
| **Dashboard** | Compare quantity sold across locations, hourly patterns, top products |
| **Report** | Filter by location / month / day → hourly product quantity table → download Excel |
| **Data Upload** | Upload raw Excel, clean names & times, save by location, download cleaned data |

## Key points

- Reports show **quantity sold** (AdjQty), not amount
- Supports 30+ locations (each saved separately)
- Time rule: 12:00 AM – 6:59 AM → +12 hours
- Product names cleaned (spacing + casing)
- Downloads available on both Data Upload and Report pages

## Run (Windows / VS Code)

Open the folder that contains `app.py` and `requirements.txt`:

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

Use the **sidebar** to switch pages. The app opens on **Dashboard**.

## Workflow

1. **Data Upload** — upload Abeokuta / Ikeja / VI… one by one, name each location, save  
2. **Report** — pick location(s), months, day filter → download quantity report  
3. **Dashboard** — compare all locations side by side  

## Structure

```
the_place_report_app/
├── app.py                 → opens Dashboard
├── pages/
│   ├── 1_Dashboard.py
│   ├── 2_Report.py
│   └── 3_Data_Upload.py
├── utils/
├── assets/logo.jpg
├── data/                  → saved locations (auto-created)
└── requirements.txt
```
=======
# Hourly-Sales-Report
>>>>>>> 59b31329a49d36d9ab1b6d8cc1effe5e11b7750d
