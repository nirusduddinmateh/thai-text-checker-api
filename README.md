# Thai Text Checker API

Python FastAPI service for checking Thai spelling issues and suggesting corrections. The service uses PyThaiNLP for tokenization and Thai dictionary lookup, and uses rapidfuzz to find similar candidate words.

## Features

- FastAPI-based JSON API
- Thai tokenization with `pythainlp.tokenize.word_tokenize(engine="newmm")`
- Thai dictionary from `pythainlp.corpus.thai_words()`
- Similar word suggestions from `rapidfuzz.process.extract`
- Custom correction rules for known misspellings
- Auto-correction endpoint for high-confidence replacements
- CORS enabled for Angular, Laravel, ERP, and other frontend clients
- Health check endpoint
- HTML playground at `/` and Swagger docs at `/docs`

## Project Structure

```text
thai-text-checker-api/
├── app/
│   ├── main.py
│   ├── schemas/
│   │   └── text_schema.py
│   ├── routes/
│   │   └── text_route.py
│   └── services/
│       └── text_checker_service.py
├── .dockerignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Requirements

- macOS on Apple Silicon, including MacBook Air M4
- Homebrew installed
- Python 3 installed via Homebrew

## Installation

```bash
brew install python
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Run the API

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Docker

Build image:

```bash
docker build -t thai-text-checker-api .
```

Run container:

```bash
docker run -d --name thai-text-checker-api -p 8000:8000 thai-text-checker-api
```

Run with Docker Compose:

```bash
docker compose up -d --build
```

Use a custom host port when `8000` is already occupied:

```bash
APP_PORT=18000 docker compose up -d --build
```

## Portainer

You do not need to upload the project to Git first unless you want Portainer to deploy directly from a Git repository.

Common options:

- Use `Stacks` in Portainer and paste the content of `docker-compose.yml` into the web editor.
- Upload this project folder to the server and run the stack from local files.
- Use a Git repository only if you want Portainer to auto-deploy from Git.

If you use Portainer Stack, use this compose file:

```yaml
services:
  thai-text-checker-api:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: thai-text-checker-api
    ports:
      - "${APP_PORT:-18000}:8000"
    restart: unless-stopped
```

If port `8000` on the host may conflict with another service, set an environment variable in Portainer Stack:

```text
APP_PORT=18000
```

Then call the API using the chosen host port, for example:

```text
http://YOUR-SERVER-IP:18000/health
```

If your Portainer host cannot build images from local source, then the practical path is:

1. Build and push the image to a registry such as Docker Hub or GitHub Container Registry.
2. Change the stack to use `image:` instead of `build:`.
3. Deploy from Portainer using that image.

## API Endpoints

### GET /health

Check service status.

Example response:

```json
{
  "status": "ok"
}
```

### GET /

Open a simple HTML playground in the browser for trying the API without curl or Postman.

### GET /docs

Open Swagger UI for interactive API documentation.

### POST /api/check

Request:

```json
{
  "text": "ภาษาไทนฃย"
}
```

Example response:

```json
{
  "original_text": "ภาษาไทนฃย",
  "items": [
    {
      "word": "ไทนฃย",
      "suggestions": ["ไทย"],
      "message": "อาจสะกดผิด"
    }
  ]
}
```

### POST /api/correct

Request:

```json
{
  "text": "ภาษาไทนฃย"
}
```

Example response:

```json
{
  "original_text": "ภาษาไทนฃย",
  "corrected_text": "ภาษาไทย",
  "changes": [
    {
      "from": "ไทนฃย",
      "to": "ไทย"
    }
  ]
}
```

## curl Examples

Health check:

```bash
curl http://127.0.0.1:8000/health
```

Spell check:

```bash
curl -X POST http://127.0.0.1:8000/api/check \
  -H "Content-Type: application/json" \
  -d '{"text":"ภาษาไทนฃย"}'
```

Auto-correct:

```bash
curl -X POST http://127.0.0.1:8000/api/correct \
  -H "Content-Type: application/json" \
  -d '{"text":"ภาษาไทนฃย"}'
```

## Notes

- Words found in the PyThaiNLP dictionary are treated as correct.
- Unknown words use rapidfuzz suggestions with a minimum similarity score of `75`.
- Auto-correction replaces only custom-rule matches or candidates with similarity above `90`.
- Empty text will return a validation error from FastAPI.