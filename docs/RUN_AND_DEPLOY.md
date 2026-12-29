# Run and deploy guide

## Local run
1. Install Python 3.10 or newer.
2. Clone the repository and install `requirements.txt`.
3. Copy `.env.example` to `.env` only if you want OpenAI generation.
4. Add your own API key locally; never commit it.
5. Run `streamlit run app.py`.

## Deploy with Streamlit Community Cloud
1. Sign in to Streamlit Community Cloud with GitHub.
2. Choose **Create app** and select `Mariyalaraghubhavesh1/GenAI-Customer-Service-Bot`, branch `main`, file `app.py`.
3. In the app's **Advanced settings / Secrets**, add:
   ```toml
   OPENAI_API_KEY = "your-key"
   OPENAI_MODEL = "gpt-4o-mini"
   ```
4. Deploy. Keep the key in Streamlit secrets, not in source code or GitHub files.

The app also works without an API key in retrieval-only mode. Deployment is not complete until the owner performs these account-side steps and checks the live URL.

## Demo questions
- How long does delivery take?
- What is the return policy?
- When are refunds processed?
- What does the warranty cover?

The included FAQ is fictional demo data, not a real company's policy.
