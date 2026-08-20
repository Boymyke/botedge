# VoxAgent Core Backend API

Production-ready backend API for the AI Phone Assistant console, providing RAG document chunking, Twilio media stream handlers, outbound campaigns scheduling, custom tools integrations, and human handoff routing.

## Setup Instructions

1. Install Python 3.12+
2. Navigate to this directory:
   ```bash
   cd app
   ```
3. Install dependencies using your preferred package manager (e.g. `pip` or `uv`):
   ```bash
   pip install -r pyproject.toml
   # or using uv:
   uv pip install -e .
   ```
4. Copy the environment template:
   ```bash
   cp .env.example .env
   ```
5. Edit `.env` and fill in your `GEMINI_API_KEY`, and optional `TWILIO` secrets.

## Database Operations

To create database schemas and seed them with a default agent, mock active numbers, and sample call transcripts:
```bash
python db/seed.py
```

## Running the Server

Start the FastAPI application server locally:
```bash
python main.py
```
By default, the server runs on `http://localhost:8000`. API documentation is available at `http://localhost:8000/docs`.

## Running Tests

To run the unit and integration tests:
```bash
pytest
```
