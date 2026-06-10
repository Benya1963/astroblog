---
name: ZvezdyPro proxy routing
description: How Flask routes are exposed — any new Flask route must be added to artifact.toml paths or the React frontend intercepts it
---

# ZvezdyPro proxy routing rule

Every Flask route must be listed in `artifacts/api-server/.replit-artifact/artifact.toml` under `paths`, otherwise the React frontend catches the request and shows its placeholder page.

**Why:** Replit proxy routes most-specific-first. React is at `/` (catch-all). Flask only wins for paths explicitly listed in its artifact.toml.

**How to apply:** When adding a new Flask route, also add it to the `paths` array in artifact.toml via `verifyAndReplaceArtifactToml`, then redeploy.

Current Flask routes and their proxy status (as of deployment):
- `/blog`, `/calc`, `/health`, `/echo`, `/feed`, `/admin`, `/full`, `/privacy`, `/about`, `/express`, `/post` — all in proxy paths ✅
- `/api/calc`, `/api/health`, `/api/echo` — also in paths ✅

**React App.tsx** redirects `/` → `/blog` so the main page shows the blog.
