import os
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

DB_FAISS_PATH = "vector_db/db_faiss"

def debug_retrieval(query):
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    if not os.path.exists(DB_FAISS_PATH):
        print("DB not found!")
        return
    
    db = FAISS.load_local(DB_FAISS_PATH, embeddings, allow_dangerous_deserialization=True)
    docs = db.similarity_search_with_score(query, k=5)
    
    print(f"--- Debugging Retrieval for: '{query}' ---")
    for i, (doc, score) in enumerate(docs):
        print(f"\nResult {i+1} (Score: {score:.4f}):")
        print(f"Source: {doc.metadata.get('source')}")
        print(f"Content: {doc.page_content[:200]}...")
        print("-" * 30)

debug_retrieval("what is the first year syllunbs of computer science")
