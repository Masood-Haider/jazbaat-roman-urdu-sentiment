from pathlib import Path

import torch
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from transformers import AutoModelForSequenceClassification, AutoTokenizer

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "roman-urdu-sentiment"
FRONTEND_DIR = BASE_DIR / "frontend"

# Same mapping as training: 0 Negative, 1 Neutral, 2 Positive
ID2LABEL = {0: "Negative", 1: "Neutral", 2: "Positive"}

# Load the model ONCE, when the server starts
tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR)
model.eval()

app = FastAPI(title="Jazbaat: Roman Urdu Sentiment Analyzer")


class PredictRequest(BaseModel):
    text: str


@app.post("/predict")
def predict(req: PredictRequest):
    text = req.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text is empty")

    inputs = tokenizer(text, truncation=True, max_length=128, return_tensors="pt")
    with torch.no_grad():
        logits = model(**inputs).logits
    probs = torch.softmax(logits, dim=-1)[0]
    idx = int(torch.argmax(probs))

    scores = {ID2LABEL[i]: round(float(p), 4) for i, p in enumerate(probs)}
    return {
        "label": ID2LABEL[idx],
        "score": round(float(probs[idx]), 4),
        "scores": scores,
    }


# Serve the web page at the root path (must come AFTER the API routes)
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")