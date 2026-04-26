# UNMAPPED — Setup & Run Guide

## What this builds
- Module 1: Skills Signal Engine (skills profile → ISCO/ESCO mapped)
- Module 2: AI Readiness & Displacement Risk (Frey-Osborne calibrated for LMICs)
- Country-agnostic: Ghana and Bangladesh configs included

---

## Setup (one time)

```bash
# 1. Clone / unzip project, go into backend
cd unmapped/backend

# 2. Create virtual environment
python -m venv venv

# 3. Activate it
source venv/bin/activate        # Mac / Linux
venv\Scripts\activate           # Windows

# 4. Install dependencies
pip install -r requirements.txt
```

---

## Run the backend

```bash
# Make sure you are in unmapped/backend/ with venv active
uvicorn main:app --reload --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
```

Test it: open http://localhost:8000 in your browser — you should see the API welcome message.

---

## Run the frontend

Just open the HTML file directly in your browser:

```bash
# Mac
open ../frontend/index.html

# Windows
start ../frontend/index.html

# Or just double-click frontend/index.html in your file explorer
```

---

## Demo the country switch

1. Fill in the form with Amara's story (phone repair, 3 languages, secondary school)
2. Click Generate — see Ghana results
3. Switch the dropdown to Bangladesh
4. Results automatically recalculate with Bangladesh wage, risk, and sector data

That's your country-agnostic demo moment.

---

## API endpoints

| Method | Endpoint | What it does |
|--------|----------|--------------|
| POST | /profile | Module 1 — generates skills profile |
| POST | /risk | Module 2 — automation risk assessment |
| GET | /config/{country} | Returns country config |
| GET | /countries | Lists available countries |
| GET | /docs | Auto-generated API docs (FastAPI built-in) |

---

## File structure

```
unmapped/
├── backend/
│   ├── main.py              # FastAPI app — all routes
│   ├── skills_mapper.py     # Module 1 logic
│   ├── risk_engine.py       # Module 2 logic
│   ├── config_loader.py     # Country config switcher
│   ├── requirements.txt
│   ├── data/
│   │   ├── frey_osborne.json    # Automation scores (Frey & Osborne 2013)
│   │   └── ilo_occupations.json # ILO ISCO-08 occupation + wage data
│   └── configs/
│       ├── ghana.json           # Sub-Saharan Africa context
│       └── bangladesh.json      # South Asia context
└── frontend/
    └── index.html           # Complete single-file frontend
```

---

## Data sources used
- Frey & Osborne (2013) — automation probability by occupation
- ILO ILOSTAT — employment and wage data
- World Bank WDI — digital infrastructure indicators  
- Wittgenstein Centre — education projections 2025-2035
- ISCO-08 — international occupational classification
- ESCO — European skills taxonomy (multilingual, portable)