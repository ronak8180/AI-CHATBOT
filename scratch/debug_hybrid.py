import os
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.retrievers import BM25Retriever
from langchain_classic.retrievers import EnsembleRetriever
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
import re

DATA_FOLDER = "data"
DB_FAISS_PATH = "vector_db/db_faiss"

def clean_text(text: str) -> str:
    text = text.replace('\u20b9', 'Rs.')
    text = re.sub(r'[^\x00-\x7F]+', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    return text

def debug_hybrid_retrieval(query):
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    # Reload chunks for BM25
    documents = []
    for filename in os.listdir(DATA_FOLDER):
        if filename.endswith(".pdf"):
            loader = PyMuPDFLoader(os.path.join(DATA_FOLDER, filename))
            data = loader.load()
            for doc in data:
                doc.page_content = clean_text(doc.page_content)
            documents.extend(data)
    
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
    chunks = text_splitter.split_documents(documents)
    
    # Load FAISS
    db = FAISS.load_local(DB_FAISS_PATH, embeddings, allow_dangerous_deserialization=True)
    
    # Setup Retrievers
    faiss_retriever = db.as_retriever(search_kwargs={'k': 5})
    bm25_retriever = BM25Retriever.from_documents(chunks)
    bm25_retriever.k = 5
    
    # Ensemble
    ensemble = EnsembleRetriever(retrievers=[bm25_retriever, faiss_retriever], weights=[0.5, 0.5])
    
    docs = ensemble.invoke(query)
    
    print(f"--- Hybrid Retrieval Results for: '{query}' ---")
    for i, doc in enumerate(docs):
        print(f"\nResult {i+1}:")
        print(f"Source: {doc.metadata.get('source')}")
        print(f"Content: {doc.page_content[:300]}...")
        print("-" * 30)

debug_hybrid_retrieval("what is the first year syllunbs of computer science")
