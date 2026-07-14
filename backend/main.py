from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.agent import ask_agent


# =====================================================
# FastAPI App
# =====================================================

app = FastAPI(
    title="AI Employee Support Agent",
    description="Employee Support Assistant powered by LangGraph, ChromaDB and Groq",
    version="1.0.0"
)


# =====================================================
# Enable CORS
# =====================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =====================================================
# Request Model
# =====================================================

class ChatRequest(BaseModel):
    query: str


# =====================================================
# Response Model
# =====================================================

class ChatResponse(BaseModel):
    response: str


# =====================================================
# Health Check Endpoint
# =====================================================

@app.get("/")
def root():

    return {
        "message": "AI Employee Support Agent is running"
    }


# =====================================================
# Chat Endpoint
# =====================================================

@app.post(
    "/chat",
    response_model=ChatResponse
)
def chat(request: ChatRequest):

    answer = ask_agent(
        request.query
    )

    return ChatResponse(
        response=answer
    )


# =====================================================
# Run Locally
# =====================================================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )