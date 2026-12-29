# Interview questions and answers

1. **What does the project do?**  
   It is a Streamlit customer-support assistant that retrieves relevant passages from business documents and can optionally use an LLM to draft an answer.

2. **What is RAG?**  
   Retrieval-Augmented Generation first retrieves relevant external information, then supplies it to a language model as context for an answer.

3. **Why use TF-IDF?**  
   TF-IDF is a lightweight, explainable lexical retrieval baseline that is easy to run locally without a hosted vector database.

4. **Is this semantic search?**  
   No. The current implementation uses lexical TF-IDF similarity. Semantic embeddings can be a future enhancement.

5. **How are documents handled?**  
   PDF text is extracted with pypdf; TXT and Markdown are decoded as UTF-8. Text is split into overlapping chunks and indexed.

6. **How are sources shown?**  
   Retrieved chunks retain their source filename and are displayed with relevance scores.

7. **What happens if no relevant passage is found?**  
   The assistant says the knowledge base does not contain enough information and directs the customer to official support.

8. **Why is an API key optional?**  
   Retrieval can be demonstrated without a paid model call. A configured OpenAI key enables generated responses.

9. **How do you protect the API key?**  
   Store it in a local .env file or deployment secrets; exclude .env from Git with .gitignore.

10. **What are the limitations?**  
    TF-IDF may miss paraphrases, scanned PDFs need OCR, and model answers still require evaluation and human oversight.

11. **How would you improve it?**  
    Add embedding-based retrieval, reranking, chunk metadata, evaluation datasets, authentication, observability and human handoff.

12. **How is it tested?**  
    Offline unit tests cover document extraction, unsupported formats, chunking, empty indexes and retrieval behavior.
