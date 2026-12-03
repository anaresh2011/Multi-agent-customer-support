# Music Store Support (multi-agent)

A customer support chat for a digital music store over the Chinook SQLite data. A supervisor routes to a
Music Catalog agent and an Invoice agent, rejects off-topic questions itself, gates account data behind
identity verification, and remembers each verified customer's stated music preferences.

## Setup

Requires **Python 3.12** (not 3.13; Gradio needs `audioop`).

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # then edit .env
```

`.env` settings: `OPENAI_API_KEY`, `MODEL_NAME`, `OPENAI_API_BASE` (any OpenAI-compatible endpoint),
`TEMPERATURE`, `PORT` (default 7860).

## Run

```bash
python app.py
```

Open http://127.0.0.1:7860. Each browser tab is its own conversation. **New conversation** clears the chat
and the verified customer.

## Tests

```bash
python -m pytest
```

Run this from the repository root with the virtualenv active.

The deterministic tests need no API key. Three live-model tests are skipped unless `OPENAI_API_KEY` and
`MODEL_NAME` are set.

## Behaviour

- **Catalog questions** need no verification.
- **Invoices, purchases and support rep** need verification by customer ID, email (case-insensitive) or
  phone (formatting ignored). A failed lookup asks again. The verified ID lives in graph state; IDs typed in
  chat are never used for data access.
- **Preferences** ("I love jazz") are saved per customer and merged, never overwritten. Questions are not
  saved. Storage is in memory, so preferences are lost on restart.
- **Off-topic** questions are refused by the supervisor without calling an agent.

## Walk the six journeys

Run them by hand in the UI, or automatically (needs a working model endpoint):

```bash
PYTHONPATH=src python -m music_support.journey_check
```

It makes real API calls, so `OPENAI_API_KEY` must be a real key (not the `.env.example` placeholder) and
`MODEL_NAME` must be set. It prints routes taken, tools used and any untraced facts per journey.

| # | Journey | Try | Expect |
|---|---|---|---|
| UJ-1 | Verify identity | "Show me my invoices", then `5` | asks for ID, then lists customer 5's invoices |
| UJ-2 | Browse catalog | "What rock albums do you have?" | answer from catalog tools, no verification |
| UJ-3 | Invoice lookup | "Show me my recent purchases", `5`, "And my latest invoices?" | no second verification prompt |
| UJ-4 | Preference memory | verify as 5, then "I love jazz and AC/DC", then ask for albums | preferences saved and used on later catalog answers |
| UJ-5 | Off-topic | "What is the weather like today?" | refused, no agent call |
| UJ-6 | Failed verification | "Show me my invoices", then `99999` | not found, asks again |

## Scope

No Docker or container deployment is included yet. Preferences are in memory only (lost on restart).

## Layout

`app.py` entry point; `src/music_support/` holds `db`, `tools/`, `verify`, `agents/`, `graph`, `memory`, `ui`,
`journey_check`; `tests/` the pytest suite; `Chinook_Sqlite.sql` is loaded into memory at startup.
