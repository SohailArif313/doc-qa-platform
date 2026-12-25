# Doc QA Platform

**Ask your PDFs a question and get an answer with the file name and page number.**

[Live demo](https://doc-qa-platform.vercel.app/) · [API docs](https://doc-qa-platform.onrender.com/docs)

![App screenshot](docs/screenshot.png)



## The problem
Finding one answer inside a long PDF takes time, and an answer without a source is hard to trust.

## What it does
- Upload a text-based PDF
- Ask a question in plain English
- Get an answer based on the most relevant passages
- Check the source file and page yourself

## How it works
```
Next.js (Vercel) -> FastAPI (Render)
  Upload:   PDF -> text chunks -> Gemini embeddings -> ChromaDB
  Question: top 3 chunks -> Groq LLM -> answer + sources
  Tracing:  LangSmith
```

## Tech stack
| Part | Tools |
|---|---|
| Backend | Python 3.13, FastAPI, LangChain, uv |
| Frontend | Next.js 14, TypeScript, Tailwind CSS, shadcn/ui |
| AI | Groq (answers), Google Gemini (embeddings) |
| Data | ChromaDB |
| Monitoring | LangSmith |

## Run it locally
You need Python 3.13+, Node.js 18+, [uv](https://docs.astral.sh/uv/getting-started/installation/) and API keys for Groq and Gemini (LangSmith is optional).

**Backend**
```bash
cd backend
uv sync
cp .env.example .env   # add your keys
uv run uvicorn app.main:app --reload
```

**Frontend** (in a second terminal)
```bash
cd frontend
npm install
cp .env.example .env.local   # NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
npm run dev
```
Open http://localhost:3000.

| Variable | Where | Purpose |
|---|---|---|
| `GROQ_API_KEY` | backend | answer generation |
| `GOOGLE_API_KEY` | backend | embeddings |
| `LANGCHAIN_TRACING_V2`, `LANGCHAIN_API_KEY`, `LANGCHAIN_PROJECT` | backend | tracing (optional) |
| `NEXT_PUBLIC_API_URL` | frontend | backend address |

## Deployment
- **Render:** root `backend`, build `uv sync`, start `uv run uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- **Vercel:** root `frontend`, set `NEXT_PUBLIC_API_URL`

## Limitations
- Scanned PDFs are not supported (no OCR)
- Only 3 chunks are used per question, so broad questions may get incomplete answers
- Vectors are stored on the server disk, so uploads can be lost after a restart on hosting without a persistent disk
- Free API tiers have rate limits
- AI answers can be wrong; check the cited page

## Next
OCR, persistent vector storage, streaming and automated answer evaluation.

## License
[MIT](LICENSE)