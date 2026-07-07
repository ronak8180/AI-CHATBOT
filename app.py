from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import csv
from datetime import datetime
from rag_chatbot import get_retrieval_qa_chain, ChatGoogleGenerativeAI

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the RAG chain
qa_chain = get_retrieval_qa_chain(rebuild=False)
llm = ChatGoogleGenerativeAI(model="gemini-3-flash-preview", temperature=0, max_retries=2)

SUBMISSIONS_FILE = os.path.join("data", "submissions.csv")

class ProfileSubmission(BaseModel):
    name: str
    city: str
    mobile: str
    inquiry: str

class ChatRequest(BaseModel):
    query: str

class ChatResponse(BaseModel):
    answer: str
    sources: list[str]

@app.post("/submit-profile")
async def submit_profile(profile: ProfileSubmission):
    # Basic validation
    if not profile.name.strip() or not profile.city.strip() or not profile.mobile.strip() or not profile.inquiry.strip():
        raise HTTPException(status_code=400, detail="All fields are required")
    
    if not profile.mobile.strip().isdigit() or len(profile.mobile.strip()) != 10:
        raise HTTPException(status_code=400, detail="Invalid 10-digit mobile number")
        
    try:
        # Ensure data directory exists
        os.makedirs("data", exist_ok=True)
        
        file_exists = os.path.exists(SUBMISSIONS_FILE)
        
        with open(SUBMISSIONS_FILE, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if not file_exists:
                # Write header if file doesn't exist
                writer.writerow(["Timestamp", "Name", "City", "Mobile", "Inquiry"])
            
            # Write student submission
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            writer.writerow([
                timestamp,
                profile.name.strip(),
                profile.city.strip(),
                profile.mobile.strip(),
                profile.inquiry.strip()
            ])
            
        return {"status": "success", "message": "Profile submitted successfully"}
    except Exception as e:
        print(f"Error saving submission: {e}")
        raise HTTPException(status_code=500, detail="Failed to save profile submission")

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    query = request.query
    if not query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    try:
        # Step 1: Optimized Search (Skipping query rewrite to save quota)
        # On free tier, every call counts. We use the raw query but clean it.
        rewritten_query = query.strip()

        # Step 2: Get response from RAG chain
        # The chain itself makes an LLM call.
        response = qa_chain.invoke({"query": rewritten_query})
        answer = response["result"]
        source_docs = response["source_documents"]

        unique_sources = []
        if answer.strip() != "Not found in  college data":
            sources_set = set()
            for doc in source_docs:
                source_name = os.path.basename(doc.metadata['source'])
                page_num = doc.metadata.get('page', 0) + 1
                sources_set.add(f"{source_name} (Page {page_num})")
            unique_sources = list(sources_set)

        # Step 3: Append a relevant link at the end of every answer
        SYLLABUS_KEYWORDS = [
            "syllabus", "subjects", "curriculum", "semester", "course content",
            "subject list", "paper", "unit", "module", "scheme"
        ]
        query_lower = rewritten_query.lower()
        is_syllabus_query = any(kw in query_lower for kw in SYLLABUS_KEYWORDS)

        if is_syllabus_query:
            answer += "\n\n---\n📚 **For more information, visit:** [MSBECL Syllabus Page](https://msbecl.ac.in/Syllabus)"
        else:
            answer += "\n\n---\n🌐 **For more details, visit:** [MSBECL Official Website](https://msbecl.ac.in/)"

        return ChatResponse(answer=answer, sources=unique_sources)

    except Exception as e:
        
        error_msg = str(e)
        print(f"Error occurred: {error_msg}")
        
        if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
            raise HTTPException(
                status_code=429, 
                detail="The AI service is currently busy or quota exceeded. Please wait a few seconds and try again."
            )
        
        raise HTTPException(status_code=500, detail="An internal error occurred. Please try again later.")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

