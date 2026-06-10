---
name: ZvezdyPro architecture
description: Stack, ports, domain, key endpoints for the ZvezdyPro astrological API project
---

# ZvezdyPro architecture

## Services
- **Flask API** — `main.py`, port 8080, artifact id `3B4_FFSkEVBkAeYMFRJ2e`
- **React frontend** — `artifacts/astro-frontend`, port 21736, catch-all at `/`, redirects to `/blog`

## Domain & URLs
- Production: `https://zvezdypro.ru` (primary), `https://astro-predict-ivtikhomirov.replit.app` (fallback)
- Albato endpoint: `POST https://zvezdypro.ru/calc`
- DNS: A record `@` → `34.111.179.208` at reg.ru

## Key Flask routes
- `/calc` POST — astrological calculation for Albato (accepts Russian focus: Здоровье/Финансы)
- `/blog` GET — blog HTML page (fetches `/feed` via JS)
- `/feed` GET — JSON array of posts (used by blog JS, NOT the blog page itself)
- `/admin` GET/POST — post management (password: check code)
- `/health` GET — `{"status":"ok"}` for health checks

## Data
- Posts stored in `posts.json` at project root — no deploy needed to add posts via /admin

## Albato quirks
- `normalize_data()` handles malformed JSON keys (full template strings as keys)
- `get_json(force=True, silent=True)` with form fallback for Content-Type issues
- `ensure_ascii=False` for Russian text in responses
