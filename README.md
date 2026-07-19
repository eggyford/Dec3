# Social App

An Instagram-like social app with a rule-based anti-bullying content
moderation layer applied to comments and DMs before they're stored.

## Stack

- **Backend**: FastAPI + SQLAlchemy + Postgres, JWT auth
- **Frontend**: React (Vite) SPA, React Router

## Moderation

Comments and DMs pass through `backend/app/moderation/filter.py` before
they're persisted:

- **Threats / self-harm encouragement** -> blocked outright
- **Targeted harassment phrases** -> blocked outright
- **Mild insults** -> flagged and queued for moderator review at
  `/moderation` (visible only to users with `is_moderator = true`);
  repeated or shouted insults escalate straight to blocked
- Text is normalized before matching (lowercased, accents stripped,
  leetspeak decoded, repeated characters collapsed, spaced-out evasion
  like `k.i.l.l` caught) to resist common filter-evasion tricks

The seed word lists in `wordlists.py` are intentionally minimal — plug a
maintained slur/profanity list in via `MODERATION_EXTRA_TERMS_PATH`
rather than hardcoding one. See that file's docstring for the format.

## Running locally

### Backend

```
cd backend
python -m venv .venv
./.venv/Scripts/pip install -r requirements.txt   # Windows
# .venv/bin/pip install -r requirements.txt       # macOS/Linux
cp .env.example .env   # edit DATABASE_URL if not using Docker's Postgres
./.venv/Scripts/uvicorn app.main:app --reload
```

Run the tests with `./.venv/Scripts/pytest`.

### Frontend

```
cd frontend
npm install
npm run dev
```

Opens at http://localhost:5173, expects the API at http://localhost:8000
(override with `VITE_API_BASE`).

### Everything via Docker

```
docker compose up --build
```

Starts Postgres + the backend API on port 8000. Run the frontend
separately with `npm run dev` as above.

## Becoming a moderator (dev only)

There's no signup flag for it yet — flip a user's `is_moderator` column
directly in the database to test the `/moderation` review queue.
