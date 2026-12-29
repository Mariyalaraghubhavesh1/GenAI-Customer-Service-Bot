# GenAI Customer Service Bot

A Python and Streamlit customer-support assistant that retrieves relevant information from business documents and optionally uses an OpenAI chat model to generate grounded answers.

## Features
- Streamlit chat interface with conversation history
- Upload PDF, TXT and Markdown knowledge documents
- TF-IDF retrieval over overlapping document chunks
- Optional OpenAI-powered answer generation
- Source passages displayed with answers
- Retrieval-only fallback when no API key is configured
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
Python, Streamlit, scikit-learn, OpenAI SDK, pypdf, python-dotenv.

## Run locally
```bash
git clone https://github.com/Mariyalaraghubhavesh1/GenAI-Customer-Service-Bot.git
cd GenAI-Customer-Service-Bot
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```
Copy `.env.example` to `.env` and add your own `OPENAI_API_KEY` to enable generated answers. Never commit the real key. Without a key, the app displays retrieved source passages.

Start:
```bash
streamlit run app.py
```

## Deployment\n\nSee [docs/RUN_AND_DEPLOY.md](docs/RUN_AND_DEPLOY.md) for local setup and Streamlit Community Cloud deployment steps.\n\n## Interview preparation\n\nSee [docs/INTERVIEW_QA.md](docs/INTERVIEW_QA.md) for project explanations and technical interview questions.\n\n## Tests
```bash
python -m unittest discover -s tests -v
```

## Limitations and responsible use
The retrieval layer is a lightweight TF-IDF baseline, not a semantic embedding database. Live model responses require a valid OpenAI API key and may incur API charges. Verify business policies and answers before production use. Do not upload confidential customer information to an untrusted deployment.

## Project status
Initial implementation. The offline retrieval code and tests are provided; live LLM behavior requires user-supplied credentials. No benchmark scores are claimed.

## Author
**Mariyala Raghubhavesh** · [GitHub](https://github.com/Mariyalaraghubhavesh1)
