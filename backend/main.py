from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langgraph_workflow import process_message
from session_manager import get_or_create_session, update_session
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Energy Advisor API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vite dev server
        "http://localhost:3000",  # Alternative dev server
        "https://ai-energy-advisor-agent.vercel.app",  # Production frontend
        "https://ai-energy-advisor-agent.vercel.app/",  # Production frontend with trailing slash
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None


class ChatResponse(BaseModel):
    response: str
    session_id: str


@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        session_id, state = get_or_create_session(request.session_id)

        # Add user message to state
        state["messages"].append({"role": "user", "content": request.message})

        # Process message
        response_text = await process_message(request.message, state)

        # Update session with the modified state
        update_session(session_id, state)

        return ChatResponse(response=response_text, session_id=session_id)
    except Exception as e:
        print(f"ERROR: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    return {"status": "ok"}
