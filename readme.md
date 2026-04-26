# UNMAPPED — Youth Skills Intelligence Platform

> *Connecting informal workers to real economic opportunities — while warning them about AI displacement risks.*

Built for the **World Bank Youth Summit Hackathon** (MIT Club Challenge)

---

## What It Does

Hundreds of millions of young workers in developing countries have real skills — phone repair, coding, multilingual communication — but no formal system recognizes them. UNMAPPED fixes that.

You enter your education, experience, and skills. UNMAPPED gives you back:

- A **portable skills profile** mapped to international standards (ISCO-08 / ESCO)
- An **AI displacement risk score** calibrated for your country's actual labor market
- **Adjacent job opportunities** with real wage data
- **Actionable recommendations** on what to learn next

Works across multiple countries without changing a line of code — just swap the config file.

---

## Modules Built

### Module 1 — Skills Signal Engine
Takes informal experience (e.g. "taught myself coding from YouTube") and maps it to:
- ISCO-08 occupation codes
- ESCO skill tags
- A portable, human-readable profile the worker themselves can understand

### Module 2 — AI Readiness & Displacement Risk
- Pulls automation probability from Frey-Osborne (2013) data
- **Calibrates it for LMICs** — automation risk in Accra is not the same as in London
- Factors in: informality rate, internet penetration, education level
- Shows durable skills to build and at-risk tasks to move away from

---

## Demo Countries
| Country | Informality Rate | Internet Penetration | Currency |
|---|---|---|---|
| Ghana | 80% | 53% | GHS |
| Bangladesh | 85% | 38% | BDT |

Switch countries with one dropdown — everything recalculates instantly. No code changes.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12 + FastAPI |
| Frontend | Vanilla HTML / CSS / JS (single file) |
| Data | Static JSON (Frey-Osborne, ILO ILOSTAT) |
| Database | None — session-based, no storage needed |
| Standards | ISCO-08, ESCO, Frey-Osborne, ILO ILOSTAT |

---

## Project Structure

```
unmapped/
├── backend/
│   ├── main.py                  # FastAPI app — all routes
│   ├── skills_mapper.py         # Maps user input → ISCO occupation codes
│   ├── risk_engine.py           # Automation risk scoring + LMIC calibration
│   ├── config_loader.py         # Loads country config files
│   ├── requirements.txt
│   ├── data/
│   │   ├── frey_osborne.json    # Automation scores by occupation (Frey-Osborne 2013)
│   │   └── ilo_occupations.json # ISCO occupation list, wages, outlook (ILO ILOSTAT)
│   └── configs/
│       ├── ghana.json           # Ghana labor market parameters
│       └── bangladesh.json      # Bangladesh labor market parameters
└── frontend/
    └── index.html               # Complete frontend — single file, no framework
```

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Health check |
| POST | `/profile` | Generate skills profile from form input |
| POST | `/risk` | Get automation risk assessment |
| GET | `/config/{country}` | Get country configuration |
| GET | `/countries` | List available countries |

Full interactive docs available at `http://localhost:8000/docs` when running locally.

---

## Running Locally

### Prerequisites
- Python 3.12+
- Git

### Setup

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/unmapped.git
cd unmapped/backend

# Create and activate virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn main:app --reload --port 8000
```

Then open `frontend/index.html` in your browser.

Backend API docs: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## Adding a New Country

Create a new file in `backend/configs/` — for example `kenya.json`:

```json
{
  "country": "Kenya",
  "country_code": "KE",
  "currency": "KES",
  "wage_floor_usd": 170,
  "wage_floor_label": "~170 USD/month (KES 22,000)",
  "informal_economy_pct": 83,
  "internet_penetration_pct": 29,
  "growth_sectors": ["Mobile technology", "Agriculture tech", "Tourism"],
  "automation_risk_note": "High informality (83%) significantly reduces near-term automation risk vs global baseline.",
  "wittgenstein_projection": {
    "secondary_enrollment_2025": "62%",
    "tertiary_growth_2025_2035": "+18%"
  }
}
```

Then add one line in `config_loader.py`:
```python
"kenya": "kenya.json",
```

That's it. The entire system now works for Kenya.

---

## Data Sources

| Dataset | Use | Source |
|---|---|---|
| Frey & Osborne (2013) | Automation probability by occupation | Oxford Martin School |
| ILO ILOSTAT | Employment, wages, sector outlook | International Labour Organization |
| World Bank WDI | Internet penetration, informality rates | World Bank Open Data |
| Wittgenstein Centre | Education projections 2025–2035 | Wittgenstein Centre for Demography |
| ISCO-08 | Occupation classification standard | ILO |
| ESCO v1.1 | Skills taxonomy | European Commission |

---

## The LMIC Calibration Logic

Raw automation scores from Frey-Osborne are calibrated for developing countries:

```
calibrated_risk = raw_risk
  - (informality_rate × 0.25)      # informal jobs automate slower
  - ((100 - internet_pct) × 0.10)  # low connectivity = slower tech adoption
  - (education_score × 0.02)       # higher education = more adaptability
```

A phone repair job with 65% global automation risk becomes ~38% risk in Ghana — because informal labor markets, low internet infrastructure, and the hands-on nature of the work in that context all reduce near-term exposure.

---

## Hackathon Challenge

This project was built for the **UNMAPPED Challenge** at the World Bank Youth Summit, in partnership with MIT clubs.

Challenge brief: Build open infrastructure that takes an informal young worker's real skills and honestly connects them to real economic opportunities — while warning them about AI risks — across multiple developing countries.

---

## License

MIT License — open for anyone to build on.
