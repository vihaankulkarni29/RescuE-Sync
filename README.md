# 🚨 RescuE-Sync

**Location-based Telegram bot** for finding the nearest 24/7 vets, NGOs, and animal clinics during an animal rescue emergency in India.

## Tech Stack
- **Backend:** Python, FastAPI, Uvicorn
- **Bot API:** Telegram Bot API via httpx
- **Database:** PostgreSQL + PostGIS (GeoAlchemy2)
- **Scraping:** Selenium + BeautifulSoup4

## Project Status — Phase 1 ✅
> Bot infrastructure shell is live. The FastAPI server receives Telegram webhook payloads, detects location messages, and echoes coordinates back.

## Quick Start
```bash
cd rescue_sync
pip install -r requirements.txt
# Add your Telegram Bot Token to .env
uvicorn bot.main:app --reload
```

## Directory Structure
```
rescue_sync/
├── bot/            # FastAPI app, webhook, Telegram API helpers
├── db/             # PostGIS models and spatial queries (Phase 2)
├── data_pipeline/  # Scrapers and seed scripts (Phase 3)
├── requirements.txt
└── .env            # Environment variables (not committed)
```

## Roadmap
- [x] Phase 1: Bot Infrastructure (FastAPI webhook + location echo)
- [ ] Phase 2: Geospatial Brain (PostGIS schemas + ST_Distance queries)
- [ ] Phase 3: Data Ingestion (Selenium scraper + DB seeding)
- [ ] Phase 4: Integration & Formatting (full Telegram UX)
