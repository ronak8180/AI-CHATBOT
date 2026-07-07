import os
from langchain_community.document_loaders import PyMuPDFLoader

def check_pdf_content(file_path):
    print(f"--- Checking {file_path} ---")
    try:
        loader = PyMuPDFLoader(file_path)
        data = loader.load()
        if not data:
            print("No data extracted!")
            return
        
        print(f"Number of pages: {len(data)}")
        for i, page in enumerate(data[:2]): # Check first 2 pages
            print(f"Page {i+1} content (first 500 chars):")
            print(page.page_content[:500])
            print("-" * 20)
    except Exception as e:
        print(f"Error reading PDF: {e}")

# Check Fee Structure and First Year Syllabus
check_pdf_content("data/Fee Structure.pdf")
check_pdf_content("data/First Year  Syllabus.pdf")
