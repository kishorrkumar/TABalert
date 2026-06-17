# 💊 MediMind AI — Phase 1 MVP

Intelligent Prescription Understanding & Medication Adherence Platform

## Features (Phase 1)
- ✅ **Scan** — Upload prescription images (JPG, PNG, WEBP)
- ✅ **Extract** — AI extracts medicine name, dosage, frequency, timing, duration, quantity, and instructions
- 🔜 **Remind** — Medication reminder scheduler (Phase 2)

## Setup

```bash
pip install -r requirements.txt
streamlit run medimind_app.py
```

## Usage
1. Open the app in your browser (http://localhost:8501)
2. Enter your **Anthropic API key** in the sidebar
3. Upload a prescription image
4. Click **Extract Medicines**
5. View structured medicine details + export as JSON

## Tech Stack
- **Frontend**: Streamlit
- **AI Vision**: Claude claude-sonnet-4-6 (Anthropic)
- **Image Processing**: Pillow

## Disclaimer
For informational purposes only. Always verify with a licensed healthcare professional.
