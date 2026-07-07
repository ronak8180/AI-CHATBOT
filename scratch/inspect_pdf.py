import os
from langchain_community.document_loaders import PyMuPDFLoader

from langchain_text_splitters import RecursiveCharacterTextSplitter

file_path = r"c:\Users\Ronak\OneDrive\Desktop\new trial\data\Diploma Syllabus of Computer Science & Engineering.pdf"
if os.path.exists(file_path):
    loader = PyMuPDFLoader(file_path)
    data = loader.load()
    
    # clean text
    import re
    def clean_text(text: str) -> str:
        text = text.replace('\u20b9', 'Rs.')
        text = re.sub(r'[^\x00-\x7F]+', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        return text

    for doc in data:
        doc.page_content = clean_text(doc.page_content)
        
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
    chunks = text_splitter.split_documents(data)
    print(f"Total chunks generated from CS syllabus: {len(chunks)}")
    for j, chunk in enumerate(chunks):
        print(f"\n--- Chunk {j+1} (Length: {len(chunk.page_content)}) ---")
        print(chunk.page_content)
else:
    print("File not found")
