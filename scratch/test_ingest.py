import os
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

DATA_FOLDER = "data"

def test_load():
    documents = []
    for filename in os.listdir(DATA_FOLDER):
        if filename.endswith(".pdf"):
            print(f"Loading {filename}")
            loader = PyMuPDFLoader(os.path.join(DATA_FOLDER, filename))
            documents.extend(loader.load())
    print(f"Loaded {len(documents)} pages")
    
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
    chunks = text_splitter.split_documents(documents)
    print(f"Created {len(chunks)} chunks")

if __name__ == "__main__":
    test_load()
