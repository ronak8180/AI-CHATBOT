import os
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

DB_FAISS_PATH = "vector_db/db_faiss"
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

def test_search():
    if not os.path.exists(DB_FAISS_PATH):
        print("DB not found")
        return
    
    db = FAISS.load_local(DB_FAISS_PATH, embeddings, allow_dangerous_deserialization=True)
    query = "computer science final year syllabus"
    docs = db.similarity_search(query, k=5)
    
    print(f"Search for: {query}")
    for i, doc in enumerate(docs):
        print(f"\nResult {i+1}:")
        print(f"Source: {doc.metadata.get('source')}")
        print(f"Content: {doc.page_content[:200]}...")

if __name__ == "__main__":
    test_search()
