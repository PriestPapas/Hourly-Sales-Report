# The Place — Multi-Location Sales Platform

## Deploy fix (duplicate URL error)

If Streamlit shows **duplicate_url_pathname**, your GitHub repo still has **old page files**.

**Delete these if they exist** (any of them):

```
pages/1_Dashboard.py
pages/1_Report.py
pages/2_Report.py
pages/2_Data_Upload.py
pages/3_Data_Upload.py
pages/Dashboard.py
pages/Report.py
pages/Data_Upload.py
```

**Keep only:**

```
app.py                    ← Dashboard (home)
pages/report.py           ← Report
pages/data_upload.py      ← Data Upload
utils/
assets/logo.jpg
requirements.txt
.streamlit/config.toml
```

Then push and reboot the app on Streamlit Cloud.

## Pages

| Nav label | File |
|-----------|------|
| Dashboard | `app.py` |
| report | `pages/report.py` |
| data upload | `pages/data_upload.py` |

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```
