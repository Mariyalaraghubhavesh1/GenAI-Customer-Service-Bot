# GenAI Customer Service Bot

[![Python project checks](https://github.com/Mariyalaraghubhavesh1/GenAI-Customer-Service-Bot/actions/workflows/python-checks.yml/badge.svg)](https://github.com/Mariyalaraghubhavesh1/GenAI-Customer-Service-Bot/actions/workflows/python-checks.yml) · [Source code](app.py) · [Interview Q&A](docs/INTERVIEW_QA.md) · [MIT License](LICENSE)

A Python and Streamlit customer-support assistant that retrieves relevant information from business documents and optionally uses an OpenAI chat model to generate grounded answers.

## Features

- Streamlit chat interface with conversation history
- Upload PDF, TXT, and Markdown knowledge documents
- TF-IDF retrieval over overlapping document chunks
- Optional OpenAI-powered answer generation
- Source passages displayed with answers
- Retrieval-only fallback when no API key is configured
- Heuristic multilingual sentiment labels: positive, neutral, negative, frustrated, urgent and sarcastic
- High-risk escalation rules, after-hours routing and 15-minute negative-conversation timeout checks
- Escalation audit records with reason, condition, queue and conversation summary
- Offline unit tests and GitHub Actions

## Architecture

```text
Customer question -> Streamlit -> Document chunking -> TF-IDF retrieval
                                      |                       |
                                      +---- relevant context--+
                                                     |
                                      Optional OpenAI chat model
                                                     |
                                            Grounded response
```

## Stack

Python, Streamlit, scikit-learn, OpenAI SDK, pypdf, and python-dotenv.

## Run locally

```bash
git clone https://github.com/Mariyalaraghubhavesh1/GenAI-Customer-Service-Bot.git
cd GenAI-Customer-Service-Bot
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your own `OPENAI_API_KEY` to enable generated answers. Never commit the real key. Without a key, the app displays retrieved source passages.

Start the app:

```bash
streamlit run app.py
```

## Deployment

See [docs/RUN_AND_DEPLOY.md](docs/RUN_AND_DEPLOY.md) for deployment guidance. Live LLM answers require a valid user-supplied API key and may incur API charges.

## Screenshots

See [screenshot capture instructions](screenshots/README.md). Only genuine captures from the running app should be added.

## Interview preparation

See [Interview Q&A](docs/INTERVIEW_QA.md) for project explanations and technical questions.

## Sentiment and escalation

See [sentiment and escalation documentation](docs/ESCALATION_AND_SENTIMENT.md) and the [internship task checklist](docs/INTERNSHIP_TASK_CHECKLIST.md). The current sentiment component is a phrase-based multilingual baseline, not a trained or calibrated model. Escalation records are session-local; exact timer execution and durable shared queues require additional infrastructure.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Limitations and responsible use

The retrieval layer is a lightweight TF-IDF baseline, not a semantic embedding database. Verify business policies and answers before production use. Do not upload confidential customer information to an untrusted deployment.

## Project status

Initial implementation. Offline retrieval code and tests are provided; live LLM behavior requires user-supplied credentials. No benchmark scores are claimed.

## Author

**Mariyala Raghubhavesh** · [GitHub](https://github.com/Mariyalaraghubhavesh1)

## License

Distributed under the [MIT License](LICENSE).
