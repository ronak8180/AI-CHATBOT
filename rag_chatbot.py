import os
import re
from typing import List

# LangChain and FAISS imports
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_classic.chains import RetrievalQA
from langchain_core.prompts import PromptTemplate
from langchain_community.retrievers import BM25Retriever
from langchain_classic.retrievers import EnsembleRetriever

import argparse
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
DATA_FOLDER = "data"
DB_FAISS_PATH = "vector_db/db_faiss"
GEMINI_API_KEY = os.getenv("GOOGLE_API_KEY", "AIzaSyDkzKzfvl7uHpzI7ByPooz2eindC4z3ZZ8") # Default as backup

# Set environment variable for Gemini
os.environ["GOOGLE_API_KEY"] = GEMINI_API_KEY

def clean_text(text: str) -> str:
    """
    Cleans extracted text by removing extra whitespaces and handling special characters.
    """
    # Replace common special characters that might cause issues
    text = text.replace('\u20b9', 'Rs.') # Replace Rupee symbol with 'Rs.'
    text = re.sub(r'[^\x00-\x7F]+', ' ', text) # Replace non-ASCII characters with spaces
    text = re.sub(r'\s+', ' ', text)  # Replace multiple spaces/newlines with a single space
    text = text.strip()
    return text

def load_and_process_pdfs(folder_path: str):
    """
    Loads all PDFs from a folder, cleans text, and splits into chunks.
    """
    documents = []
    if not os.path.exists(folder_path):
        print(f"Error: Folder '{folder_path}' not found.")
        return []

    print("--- Loading PDFs from folder ---")
    for filename in os.listdir(folder_path):
        if filename.endswith(".pdf"):
            file_path = os.path.join(folder_path, filename)
            print(f"Loading: {filename}")
            try:
                loader = PyMuPDFLoader(file_path)
                data = loader.load()
                
                # Add metadata and clean text
                for doc in data:
                    doc.page_content = clean_text(doc.page_content)
                    # Metadata (source and page) is already added by PyMuPDFLoader, 
                    # but we ensure it's there.
                documents.extend(data)
            except Exception as e:
                print(f"Could not load {filename}: {e}")

    print(f"Total pages loaded: {len(documents)}")
    
    # Split documents into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1500,
        chunk_overlap=200
    )
    chunks = text_splitter.split_documents(documents)
    print(f"Total chunks created: {len(chunks)}")
    return chunks

def create_vector_db():
    """
    Creates FAISS vector database from PDF chunks.
    """
    chunks = load_and_process_pdfs(DATA_FOLDER)
    if not chunks:
        print("No documents found to process.")
        return None

    print("--- Creating Embeddings (This may take a moment) ---")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    db = FAISS.from_documents(chunks, embeddings)
    db.save_local(DB_FAISS_PATH)
    print(f"Vector database saved to {DB_FAISS_PATH}")
    return db

def get_retrieval_qa_chain(rebuild: bool = False):
    """
    Sets up the RAG chain with Hybrid Search (FAISS + BM25) and Gemini.
    """
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    # Check if database needs rebuild (either explicitly requested or missing)
    should_rebuild = rebuild or not os.path.exists(DB_FAISS_PATH)
    
    # Check if any PDF file is newer than the FAISS index database
    if not should_rebuild and os.path.exists(DB_FAISS_PATH):
        index_file = os.path.join(DB_FAISS_PATH, "index.faiss")
        if os.path.exists(index_file):
            db_mtime = os.path.getmtime(index_file)
            for filename in os.listdir(DATA_FOLDER):
                if filename.endswith(".pdf"):
                    file_path = os.path.join(DATA_FOLDER, filename)
                    if os.path.getmtime(file_path) > db_mtime:
                        print(f"Detected updated/new PDF file '{filename}'. Rebuilding vector database...")
                        should_rebuild = True
                        break
        else:
            should_rebuild = True

    # 1. Load or create chunks for retrievers
    if should_rebuild:
        print("Rebuilding/Creating vector database...")
        chunks = load_and_process_pdfs(DATA_FOLDER)
        if not chunks: return None
        db = FAISS.from_documents(chunks, embeddings)
        db.save_local(DB_FAISS_PATH)
    else:
        print("Loading existing vector database...")
        db = FAISS.load_local(DB_FAISS_PATH, embeddings, allow_dangerous_deserialization=True)
        # We still need fresh chunks for BM25 to match current files
        print("Syncing keyword search (BM25) with current files...")
        chunks = load_and_process_pdfs(DATA_FOLDER)

    # 2. Setup Retrievers
    faiss_retriever = db.as_retriever(search_kwargs={'k': 8})
    bm25_retriever = BM25Retriever.from_documents(chunks)
    bm25_retriever.k = 8
    
    # 3. Create Ensemble Retriever (Hybrid Search)
    ensemble_retriever = EnsembleRetriever(
        retrievers=[bm25_retriever, faiss_retriever],
        weights=[0.5, 0.5] # Equal weight to keywords and semantics
    )

    # Initialize Gemini LLM
    llm = ChatGoogleGenerativeAI(model="gemini-3-flash-preview", temperature=0, max_retries=2)

    # Define strict prompt template
    prompt_template = """You are a helpful college assistant. 
Use the following pieces of college data (context) to answer the user's question.
The user's question might contain typos (e.g., "fess" instead of "fees", "syylubs" instead of "syllabus"). 
Try to understand the intent and answer accurately based ONLY on the context provided.

FORMATTING RULES:
- Use **Bold Headers** for sections (e.g., Semester, Department).
- Use bullet points (-) for lists (e.g., subject lists, rules).
- Use Markdown Tables for data comparisons or fee structures.
- Keep it organized and professional.

If the context does not contain the answer, strictly say "Not found in college data".

Context: {context}

Question: {question}

Answer:"""

    PROMPT = PromptTemplate(
        template=prompt_template, input_variables=["context", "question"]
    )

    # Create RetrievalQA chain
    chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=ensemble_retriever,
        return_source_documents=True,
        chain_type_kwargs={"prompt": PROMPT}
    )
    
    return chain

def start_chatbot(rebuild: bool = False):
    """
    Main loop for the CLI chatbot.
    """
    print("\n" + "="*50)
    print("Welcome to the College Chatbot!")
    print("Type 'exit' to quit.")
    print("="*50 + "\n")

    qa_chain = get_retrieval_qa_chain(rebuild=rebuild)
    llm = ChatGoogleGenerativeAI(model="gemini-3-flash-preview", temperature=0)

    while True:
        query = input("\nStudent: ")
        
        if query.lower() in ['exit', 'quit', 'bye']:
            print("Goodbye!")
            break
        
        if not query.strip():
            continue

        try:
            # Clean and Rewrite the query for better retrieval
            try:
                rewrite_prompt = (
                    "Rewrite the following user question into a concise 3-5 word search query. "
                    "Fix typos and keep only technical keywords. "
                    "Output ONLY the query text. No explanations.\n\n"
                    f"Question: {query}\n\n"
                    "Search Query:"
                )
                rewritten_query = llm.invoke(rewrite_prompt).content.strip().strip('"').strip("'")
                
                # If the LLM returned a long explanation instead of a short query, fallback
                if len(rewritten_query.split()) > 10:
                    print("(LLM response too long, using original query for search)")
                    rewritten_query = query
                else:
                    print(f"(Search optimized to: {rewritten_query})")
            except Exception as e:
                print(f"(Query optimization failed, using original: {e})")
                rewritten_query = query
            
            # Get response from RAG chain using the rewritten query
            response = qa_chain.invoke({"query": rewritten_query})
            answer = response["result"]
            source_docs = response["source_documents"]

            # Try to print answer, handle encoding errors if they occur
            try:
                print(f"\nBot: {answer}")
            except UnicodeEncodeError:
                print(f"\nBot: {answer.encode('ascii', 'ignore').decode('ascii')}")

            # Show sources if answer is found
            if answer.strip() != "Not found in college data":
                print("\nSources:")
                unique_sources = set()
                for doc in source_docs:
                    source_name = os.path.basename(doc.metadata['source'])
                    page_num = doc.metadata.get('page', 0) + 1
                    unique_sources.add(f"- {source_name} (Page {page_num})")
                
                for s in unique_sources:
                    print(s)
        
        except Exception as e:
            print(f"Error processing query: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="College RAG Chatbot")
    parser.add_argument("--rebuild", action="store_true", help="Rebuild the vector database from scratch")
    args = parser.parse_args()
    
    start_chatbot(rebuild=args.rebuild)
