# smart-otp-rule-engine

A FastAPI backend that receives OTP messages, parses out the code and service automatically, and triggers webhooks when custom rules match.

## What it does

You send it an OTP message (like the ones you get from your bank), and it:
- Extracts the OTP code and figures out what service sent it
- Saves the record to a PostgreSQL database
- Checks your custom rules and fires a webhook if anything matches

## Stack

- FastAPI + asyncpg + SQLAlchemy (async)
- PostgreSQL
- Pydantic for validation

## Running it locally
```bash
git clone https://github.com/shalom-ezekiel/smart-otp-rule-engine.git
cd smart-otp-rule-engine
pip install -r requirements.txt
```

Create a `.env` file:
```
API_KEY=changeme
DATABASE_URL=postgresql+asyncpg://postgres:yourpassword@localhost:5433/automation
```
```bash
uvicorn main:app --reload
```

Docs at `http://localhost:8000/docs`

## Auth

All endpoints need an `X-API-Key` header.