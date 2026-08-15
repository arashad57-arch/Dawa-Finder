
# DawaFinder Egypt — MVP

A runnable prototype for an AI-powered Smart Medicine Availability Finder in Egypt.

## Features

- Arabic and English medicine queries
- Fuzzy medicine-name matching
- Medicine interpretation step
- Simulated pharmacy inventory
- Availability and distance ranking
- Map display
- Pharmacy inventory update portal
- Medical safety disclaimer

## Run locally

1. Install Python 3.10 or later.
2. Open a terminal in this folder.
3. Install requirements:

```bash
pip install -r requirements.txt
```

4. Start the app:

```bash
streamlit run app.py
```

Your browser should open automatically.

## Suggested demo query

```text
عايز اوجمنتين ١ جرام في مدينة نصر
```

Then click **Find Medicine**, confirm the interpreted medicine, and click **Yes, Search Pharmacies**.

## Notes

All pharmacy names, phone numbers, inventory quantities, and availability values in this MVP are simulated for demonstration purposes.
