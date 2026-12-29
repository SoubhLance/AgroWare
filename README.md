# AgroWare

A web app that helps Indian farmers identify crop diseases from leaf photos, ask farming questions in four languages, and get crop recommendations.

## What it does

| Feature | How it works |
|---|---|
| **Disease diagnosis** | EfficientNet-B0 classifies a leaf photo into 25 classes across corn, paddy, potato, tomato and wheat |
| **AgroBot chat** | Answers in English, Hindi, Punjabi and Hinglish from a FAQ, with optional Gemini support |
| **Crop recommendation** | Suggests crops for a location and month, using a separately hosted service |
| **Farm tools** | Field map, crop tracking, weather and market pages |

## Architecture

The browser talks only to the backend. The backend runs the disease model and forwards chat and crop requests.

```mermaid
flowchart LR
    B[Browser] --> F[frontend<br/>React]
    F -->|"/api"| A[backend<br/>FastAPI + PyTorch]
    A --> C[chatbot<br/>FastAPI + FAQ]
    A --> R[Crop recommendation<br/>hosted on Render]
    C -.optional.-> G[Gemini]
    F --> S[Supabase login]
```

| Folder | Contents |
|---|---|
| [`frontend/`](frontend/README.md) | React, TypeScript, Vite, Tailwind |
| [`backend/`](backend/README.md) | API, trained model, training notebooks |
| [`chatbot/`](chatbot/README.md) | FAQ matching and Gemini |

## Setup

Copy the settings file and fill in what you need. All three services read this one file.

```bash
git clone https://github.com/SoubhLance/AgroWare.git
cd AgroWare
cp .env.example .env
```

| Variable | Needed for |
|---|---|
| `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY` | Google and email login |
| `VITE_GOOGLE_MAPS_API_KEY` | Field map |
| `GEMINI_API_KEY` | Better chat answers. Without it, the bot uses the FAQ only |

### Demo login

Works without Supabase:

| Username | Password |
|---|---|
| `Admin` | `admin123` |

It is checked in the browser and is for demonstration only. It does not protect the API or any private data.

### Google and email login

Create a Supabase project and run [`frontend/supabase/profile.sql`](frontend/supabase/profile.sql) in its SQL editor. Google login also needs the Google provider turned on in Supabase.

### Run with Docker

```bash
docker compose up --build
```

Open http://localhost:8080. The first build downloads PyTorch, so it takes a while.

### Run without Docker

Needs Python 3.12 and Node 22 or newer. Use three terminals, each starting in the repository root (Windows PowerShell shown).

```powershell
# 1. Chatbot, port 8001
cd chatbot
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app:app --port 8001
```

```powershell
# 2. Backend, port 8000
cd backend
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app.main:app --port 8000
```

```powershell
# 3. Frontend, port 8080
cd frontend
npm ci
npm run dev
```

## API

Interactive docs are at http://localhost:8000/docs when running without Docker.

| Endpoint | Purpose |
|---|---|
| `GET /api/health` | Service and model status |
| `POST /api/disease/predict` | Form data: `image`, optional `language` (`en`, `hi`, `pa`) |
| `POST /api/chat` | JSON: `message`, optional `language` |
| `POST /api/crops/recommend` | JSON: `location`, `month` (1 to 12) |

## Tests

After installing `requirements-dev.txt` in the backend and chatbot environments:

```powershell
cd backend;  .venv\Scripts\python -m pytest
cd chatbot;  .venv\Scripts\python -m pytest
cd frontend; npm test
```

## Model accuracy

EfficientNet-B0 scores about **82%** on held-out test images. Accuracy is much lower on paddy than on the other crops, because the paddy photos are mostly wide field views. More detail is in the [backend README](backend/README.md).

## Datasets and other weights

The app runs with the files in this repository. The image datasets and the other trained weights are only needed for training, and are kept in a private archive. See [Private archive](backend/README.md#private-archive).

## Known limitations

- The model always picks one of its 25 classes, even for a photo that is not a leaf. Results below 60% confidence are marked as uncertain.
- Treatment advice exists for 4 of the 25 classes: Corn Common Rust, Wheat Stripe Rust, Paddy Blast and Potato Late Blight.
- The crop recommendation service is not part of this repository. Set `CROP_API_URL` to use another one.
- Some frontend pages still show sample data.
- Predictions are estimates. Farmers should confirm with an agriculture officer before spraying.
