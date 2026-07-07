import os
from langchain_community.retrievers import BM25Retriever
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

DATA_FOLDER = "data"

def test_bm25():
    documents = []
    # Only load First Year Syllabus for testing
    loader = PyMuPDFLoader(os.path.join(DATA_FOLDER, "First Year  Syllabus.pdf"))
    data = loader.load()
    documents.extend(data)
    
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
    chunks = text_splitter.split_documents(documents)
    
    bm25 = BM25Retriever.from_documents(chunks)
    bm25.k = 5
    
    query = "what is the first year syllunbs of computer science"
    results = bm25.invoke(query)
    
    print(f"--- BM25 Test for: '{query}' ---")
    if not results:
        print("No results found!")
    for i, doc in enumerate(results):
        print(f"Result {i+1}: {doc.page_content[:100]}...")

test_bm25()
