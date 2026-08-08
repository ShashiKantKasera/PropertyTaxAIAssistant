# Property Tax AI Chatbot — Gemini + Excel

A public-ready web chatbot that answers natural-language questions from a property-tax Excel file.

## Architecture

Browser → FastAPI → Pandas Excel query engine → Gemini 2.5 Flash → Answer

Gemini is used for natural-language understanding and answer generation. Pandas performs the actual filtering/aggregation against Excel, which is safer and more deterministic than asking the LLM to invent calculations.

## Features

- Ask questions in normal English
- Property-tax specific queries
- Filters by circle, locality, usage, owner, PTIN, etc.
- Aggregations such as total dues, total demand, average plinth area and property counts
- Shows the records used for the answer
- Gemini API key remains on the server
- Excel can be replaced without changing the frontend
- Ready for Render / Cloud Run / Railway-style deployment

## 1. Create a Gemini API key

Create an API key in Google AI Studio.

Official documentation:
https://ai.google.dev/gemini-api/docs/api-key

Set it in `.env`:

GEMINI_API_KEY=your_key_here

Do NOT put the key in HTML/JavaScript and do NOT commit `.env` to GitHub.

## 2. Run locally on Windows

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` and add your Gemini API key.

Then:

```powershell
uvicorn app.main:app --reload
```

Open:

http://127.0.0.1:8000

## 3. Example questions

- How many properties are there?
- What is the total property tax due?
- Show properties in Banjara Hills
- Which locality has the highest total dues?
- How much arrear tax is pending?
- Show commercial properties with dues above 10000
- What is the total demand in Circle-I?
- Give me the property details for PTIN202600001
- Who owns PTIN202600050?
- What is the average plinth area?
- How many residential properties are there?

## 4. Important public deployment note

The Gemini free tier has rate limits. A public application means every visitor can consume the same API quota. Add rate limiting/authentication before exposing it to many users.

The current Google documentation lists `gemini-2.5-flash` as a stable model and documents free-tier availability. Limits can change, so check Google's pricing page before production deployment.

## 5. Deploy on Render

1. Push this project to GitHub.
2. Create a new Web Service in Render.
3. Build command:

```text
pip install -r requirements.txt
```

4. Start command:

```text
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

5. Add environment variable:

```text
GEMINI_API_KEY = your_real_key
```

6. Deploy.

Never commit the real API key to GitHub.

## Data privacy

The sample workbook contains synthetic/demo property records. If you replace it with real GHMC property data, treat owner names, mobile numbers, PTINs and tax information as sensitive operational data. Do not make a real dataset public unless you have authorization and appropriate access controls.

## Scaling

For 100–10,000 rows, this design is simple and useful.

For larger datasets, move Excel data into PostgreSQL/PostGIS or SQL Server and keep Gemini as the natural-language layer. Do not send the entire database to Gemini on every request.
