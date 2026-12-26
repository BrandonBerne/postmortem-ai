# Postmortem AI

A privacy-first CLI and FastAPI tool that generates blameless SRE postmortems and runbooks from incident transcripts.

## Features

- **Privacy-First**: Local PII/secret scrubbing via regex.
- **Automated Generation**: Uses local LLMs (OpenAI-compatible) to generate structured Markdown reports.
- **Versatile Input**: Supports `.txt`, `.md`, and `stdin`.
- **History Tracking**: Stores past reports in a local SQLite database.
- **API Access**: Minimal FastAPI server for integration.

## Setup

1. **Clone the repo**
2. **Create a virtual environment**:
   ```bash
   python3 -m venv venv
   source venv.py/bin/activate
   ```
3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Configure Environment**:
   Copy `.env.example` to `.env` and set `LLM_BASE_URL`.

## Usage

### CLI

Generate a postmortem from a file:
```bash
python src/cli.py --file samples/sample_incident.txt --mode postmortem
```

Generate both postmortem and runbook:
```bash
python src/cli.py --file samples/sample_incident.txt --mode both
```

Dry run (no LLM calls):
```bash
python src/cli.py --file samples/sample_incident.txt --dry-run
```

### API

Start the server:
```bash
uvicorn src.api:app --host 0.0.0.0 --port 8000
```

Endpoints:
- `POST /postmortem`: Submit incident data.
- `GET /history`: Retrieve past reports.
- `GET /health`: Health check.

## Docker

Run with Docker Compose:
```bash
docker-compose up --build
```

## Development

Run tests:
```bash
pytest
```

