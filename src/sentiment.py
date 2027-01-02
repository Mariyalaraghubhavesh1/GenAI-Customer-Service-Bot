"""Deterministic multilingual sentiment/risk baseline; not a trained classifier."""
from dataclasses import dataclass
import re

@dataclass(frozen=True)
class SentimentResult:
    label: str
    confidence: float
    scores: dict

# Curated phrase lists: English, Hindi (Latin script), and Telugu (Latin script).
LEXICON = {
    "positive": ["thank you", "thanks", "great", "good", "excellent", "happy", "helpful", "resolved", "dhanyavad", "bahut accha", "bagundi", "chala bagundi"],
    "negative": ["bad", "poor", "wrong", "disappointed", "not working", "problem", "issue", "bekar", "chedda", "pani cheyatledu"],
    "frustrated": ["angry", "furious", "fed up", "unacceptable", "ridiculous", "again and again", "still waiting", "worst", "pareshan", "chiraku", "visుగు", " విసుగు"],
    "urgent": ["urgent", "immediately", "asap", "right now", "emergency", "locked out", "can't access", "cannot access", "తక్షణం", "abhi"],
    "sarcastic": ["yeah right", "great job", "just perfect", "what a surprise", "thanks for nothing", "wow amazing"],
}

def _hits(text, phrases):
    lowered = text.casefold()
    return sum(1 for phrase in phrases if phrase.casefold() in lowered)

def analyze_sentiment(message: str, history=()) -> SentimentResult:
    text = " ".join([*(str(x) for x in history[-6:]), str(message)])
    scores = {name: _hits(text, terms) for name, terms in LEXICON.items()}
    if scores["sarcastic"]:
        label = "sarcastic"
    elif scores["urgent"]:
        label = "urgent"
    elif scores["frustrated"]:
        label = "frustrated"
    elif scores["negative"]:
        label = "negative"
    elif scores["positive"]:
        label = "positive"
    else:
        label = "neutral"
    total = sum(scores.values())
    confidence = 0.55 if label == "neutral" else min(0.95, 0.60 + 0.08 * max(0, scores[label]-1) + 0.03 * (total-1))
    return SentimentResult(label, round(confidence, 2), scores)
