# Multilingual sentiment and escalation

## Implemented baseline
The app includes a deterministic, phrase-based multilingual sentiment/risk baseline covering selected English, Hindi transliterations and Telugu transliterations. It labels messages positive, neutral, negative, frustrated, urgent or sarcastic and returns a heuristic confidence score. This is **not** a trained multilingual ML model; language coverage and sarcasm detection are limited and must be evaluated before operational use.

## Routing rules
- Account compromise, duplicate payment and legal-threat phrases immediately create a priority human-review escalation.
- Urgent or sarcastic complaints outside business hours (default Monday–Friday, 09:00–18:00 Asia/Kolkata) route to the on-call queue.
- Normal negative complaints outside business hours are scheduled for the next weekday opening.
- Negative/frustrated/sarcastic conversations unresolved for 15 minutes trigger priority human review when the app evaluates the conversation again.

## Audit record
Every escalation record stores timestamp, reason, activated condition, queue and a short conversation summary. Records currently live in Streamlit session state only; they are not durable across restarts or shared between agents. A production queue/database and authenticated agent console are required for durable operations.

## Configuration and caveats
Business hours and timezone are configurable in the module defaults. Public holidays are not currently modeled. The 15-minute threshold is evaluated on incoming messages or subsequent app interactions; a durable background scheduler is required to fire at exactly 15 minutes when no new interaction occurs. Never treat heuristic confidence as calibrated probability. Human review is required for risk decisions.
