# 🌾 AgroWare — Multilingual Agriculture Chatbot

A farmer-centric, dataset-driven chatbot that answers agriculture queries in **English**, **Hindi**, **Punjabi (Gurmukhi)**, and **Hinglish** — powered by TF-IDF intent matching, with optional Gemini support. Part of [AgroWare](../README.md).

---

## ✨ Features

- **Multilingual Support** — English, Hindi (हिन्दी), Punjabi (ਪੰਜਾਬੀ), Hinglish
- **Auto Language Detection** — detects script (Devanagari / Gurmukhi / Latin) + Hinglish keyword heuristic
- **Manual Language Override** — pass a `language` parameter to force a specific language
- **TF-IDF + Cosine Similarity** — fast, offline intent matching
- **Optional Gemini** — rewords strong matches and answers unmatched questions; without a key the bot uses the FAQ and a helpline message
- **23 Agriculture Intents** — irrigation, fertilizers, pest control, soil testing, government schemes, market prices & more
- **Hot Reload** — update the FAQ dataset without restarting the server
- **Swagger UI** — interactive API docs at `/docs`

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | Python 3.12 + FastAPI |
| Intent Matching | scikit-learn (TF-IDF + Cosine Similarity) |
| Language Detection | Unicode script analysis + keyword heuristic |
| Knowledge Base | JSON (`dataset/agri_faq.json`) |
| Server | Uvicorn |

---

## 📁 Project Structure

```
chatbot/
├── app.py                        # FastAPI entry point
├── dataset/
│   └── agri_faq.json             # Knowledge base (23 intents × 4 languages)
├── utils/
│   ├── __init__.py
│   ├── preprocessing.py          # Unicode-aware text normalization
│   ├── language_detector.py      # Script-based + Hinglish detection
│   ├── intent_matcher.py         # TF-IDF engine (per-language vectorizers)
│   └── gemini_refiner.py         # Optional Gemini calls
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/SoubhLance/AgroWare.git
cd AgroWare/chatbot
```

### 2. Create a virtual environment

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the server

```bash
uvicorn app:app --port 8001
```

### 5. Open the API docs

Visit **http://localhost:8001/docs** for the interactive Swagger UI.

---

## 📡 API Endpoints

### `GET /` — Health Check

```json
{ "service": "AgroWare Chatbot", "status": "running", "version": "1.0.0" }
```

### `POST /chat` — Send a Query

**Request:**
```json
{
  "message": "How often should I irrigate wheat?",
  "language": null
}
```

**Response:**
```json
{
  "reply": "Wheat generally requires 4-6 irrigations depending on soil type and weather...",
  "detected_language": "en",
  "matched_intent": "wheat_irrigation",
  "confidence": 0.5515
}
```

> Set `"language"` to `"en"`, `"hi"`, `"pa"`, or `"hinglish"` to override auto-detection.

### `GET /languages` — List Supported Languages

### `POST /reload` — Hot-Reload the Dataset

---

## 🌐 Supported Languages

| Code | Language | Script |
|------|----------|--------|
| `en` | English | Latin |
| `hi` | Hindi | Devanagari (देवनागरी) |
| `pa` | Punjabi | Gurmukhi (ਗੁਰਮੁਖੀ) |
| `hinglish` | Hinglish | Latin (romanized Hindi) |

---

## ➕ Adding New Intents

Edit `dataset/agri_faq.json` and add a new entry:

```json
{
  "intent": "your_intent_name",
  "patterns": {
    "en": ["English pattern 1", "English pattern 2"],
    "hi": ["हिंदी पैटर्न"],
    "pa": ["ਪੰਜਾਬੀ ਪੈਟਰਨ"],
    "hinglish": ["hinglish pattern"]
  },
  "responses": {
    "en": "English response",
    "hi": "हिंदी जवाब",
    "pa": "ਪੰਜਾਬੀ ਜਵਾਬ",
    "hinglish": "Hinglish jawab"
  }
}
```

Then call `POST /reload` or restart the server.

