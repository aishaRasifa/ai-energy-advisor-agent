from typing import Dict
import uuid
from langgraph_workflow import ConversationState

# In-memory session store (in production, use Redis or database)
sessions: Dict[str, ConversationState] = {}


def get_or_create_session(session_id: str | None = None) -> tuple[str, ConversationState]:
    """Get existing session or create new one"""
    if session_id and session_id in sessions:
        return session_id, sessions[session_id]
    
    new_session_id = str(uuid.uuid4())
    new_state: ConversationState = {
        "messages": [],
        "user_name": None,
        "monthly_units": None,
        "energy_query": None,
        "category": None,
        "session_id": new_session_id,
        "all_fields_collected": False
    }
    sessions[new_session_id] = new_state
    return new_session_id, new_state


def update_session(session_id: str, state: ConversationState):
    """Update session state"""
    sessions[session_id] = state


def get_session(session_id: str) -> ConversationState | None:
    """Get session by ID"""
    return sessions.get(session_id)
