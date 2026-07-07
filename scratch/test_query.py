import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag_chatbot import get_retrieval_qa_chain

# Initialize chain
qa_chain = get_retrieval_qa_chain(rebuild=False)

# Query
query = "what is Diploma syllabus of computer science"
print(f"Querying: '{query}'...\n")

response = qa_chain.invoke({"query": query})
print("=== Bot Answer ===")
print(response["result"])

print("\n=== Sources ===")
for i, doc in enumerate(response["source_documents"]):
    print(f"\nChunk {i+1} from {os.path.basename(doc.metadata['source'])} (Page {doc.metadata.get('page', 0)+1}):")
    print(doc.page_content[:200] + "...")
