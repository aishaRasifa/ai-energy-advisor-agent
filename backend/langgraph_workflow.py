from typing import TypedDict, Annotated, Literal
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
import operator
import os
import re
from supabase_client import get_supabase_client, store_conversation_data
from webhook_client import send_webhook
import json

# Initialize LLM
try:
    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
except Exception as e:
    print(f"Warning: Could not initialize OpenAI client: {e}")
    print("Please set OPENAI_API_KEY in your .env file")
    llm = None


class ConversationState(TypedDict):
    messages: Annotated[list, operator.add]
    user_name: str | None
    monthly_units: int | None
    energy_query: str | None
    category: Literal["home_energy_agent", "high_consumption_agent", "renewable_energy_agent"] | None
    session_id: str | None
    all_fields_collected: bool


def start_node(state: ConversationState) -> ConversationState:
    """Receive user message and forward to router"""
    return state


def router_node(state: ConversationState) -> ConversationState:
    """Classify intent and route to appropriate agent"""
    # Only route if category is not already set
    if state.get("category"):
        return state
    
    messages = state.get("messages", [])
    if not messages:
        return state
    
    last_message = messages[-1].get("content", "") if isinstance(messages[-1], dict) else str(messages[-1])
    
    # Simple keyword-based routing (can be enhanced with LLM)
    last_message_lower = last_message.lower()
    
    # High consumption keywords
    if any(keyword in last_message_lower for keyword in ["high", "abnormal", "excessive", "too much", "very high", "unusual"]):
        category = "high_consumption_agent"
    # Renewable energy keywords
    elif any(keyword in last_message_lower for keyword in ["solar", "wind", "renewable", "green energy", "solar panel", "renewable source"]):
        category = "renewable_energy_agent"
    # Default to home energy
    else:
        category = "home_energy_agent"
    
    state["category"] = category
    return state


def home_energy_node(state: ConversationState) -> ConversationState:
    """Home Energy Agent - collects user info"""
    return collect_agent_info(state, "home_energy_agent")


def high_consumption_node(state: ConversationState) -> ConversationState:
    """High Consumption Agent - collects user info"""
    return collect_agent_info(state, "high_consumption_agent")


def renewable_energy_node(state: ConversationState) -> ConversationState:
    """Renewable Energy Agent - collects user info"""
    return collect_agent_info(state, "renewable_energy_agent")


def collect_agent_info(state: ConversationState, agent_type: str) -> ConversationState:
    """Generic function to collect required information from user"""
    # If all fields already collected, just return
    if state.get("all_fields_collected"):
        return state

    messages = state.get("messages", [])
    user_name = state.get("user_name")
    monthly_units = state.get("monthly_units")
    energy_query = state.get("energy_query")
    category = state.get("category", agent_type)

    if not messages:
        return state

    last_message = messages[-1].get("content", "") if isinstance(messages[-1], dict) else str(messages[-1])
    
    # Extract information from conversation
    if not user_name:
        # Try to extract name from message
        extracted_name = None

        # Check for explicit name patterns
        message_lower = last_message.lower()
        if "name is" in message_lower or "i'm" in message_lower or "i am" in message_lower or "im " in message_lower:
            # Simple extraction (can be enhanced)
            parts = last_message.split()
            for i, word in enumerate(parts):
                if word.lower() in ["is", "i'm", "am", "im"] and i + 1 < len(parts):
                    extracted_name = parts[i + 1].strip(".,!?")
                    break
            # Also check for "my name is" pattern
            if not extracted_name and "my name is" in message_lower:
                idx = message_lower.find("my name is")
                if idx != -1:
                    name_part = last_message[idx + len("my name is"):].strip()
                    extracted_name = name_part.split()[0].strip(".,!?")

        # If no explicit pattern found, check if this looks like a direct name answer
        # A direct name answer would be: single word, or first name + last name, reasonable length
        if not extracted_name:
            cleaned_message = last_message.strip()
            words = cleaned_message.split()

            # Single word (likely a name)
            if len(words) == 1 and len(cleaned_message) >= 2 and len(cleaned_message) <= 50:
                # Check if it looks like a name (not a number, not too short/long)
                if not cleaned_message.isdigit() and cleaned_message.replace(" ", "").isalpha():
                    # Additional check: don't accept very common words as names
                    common_words = {"the", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by", "an", "as", "if", "it", "is", "was", "be", "are", "were", "been", "have", "has", "had", "do", "does", "did", "will", "would", "could", "should", "may", "might", "must", "can", "im", "i", "me", "my", "mine", "you", "your", "yours", "he", "him", "his", "she", "her", "hers", "we", "us", "our", "ours", "they", "them", "their", "theirs"}
                    if cleaned_message.lower() not in common_words:
                        extracted_name = cleaned_message
            # First and last name
            elif len(words) == 2 and all(len(word) >= 2 and len(word) <= 30 for word in words):
                if all(word.replace(" ", "").isalpha() for word in words):
                    # Check that neither word is a common word or preposition
                    common_words = {"the", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by", "an", "as", "if", "it", "is", "was", "be", "are", "were", "been", "have", "has", "had", "do", "does", "did", "will", "would", "could", "should", "may", "might", "must", "can", "im", "i", "me", "my", "mine", "you", "your", "yours", "he", "him", "his", "she", "her", "hers", "we", "us", "our", "ours", "they", "them", "their", "theirs"}
                    if not any(word.lower() in common_words for word in words):
                        extracted_name = cleaned_message

        if extracted_name:
            user_name = extracted_name
            state["user_name"] = user_name
        else:
            response = "Hello! I'm your Energy Advisor. To help you better, could you please tell me your name?"
            state["messages"] = state.get("messages", []) + [{"role": "assistant", "content": response}]
            return state
    
    if not monthly_units:
        # Try to extract units from message
        numbers = re.findall(r'\d+', last_message)
        if numbers:
            try:
                extracted_units = int(numbers[0])
                # Validate reasonable range (1 to 100000)
                if 1 <= extracted_units <= 100000:
                    monthly_units = extracted_units
                    state["monthly_units"] = monthly_units
            except:
                pass

        if not monthly_units:
            response = f"Thank you, {user_name}! Could you please tell me your monthly energy consumption in units?"
            state["messages"] = state.get("messages", []) + [{"role": "assistant", "content": response}]
            return state
    
    if not energy_query:
        # Look for the first user message that is not a simple answer to our questions
        # This should be the original query that started the conversation
        for msg in messages:
            content = msg.get("content", "") if isinstance(msg, dict) else str(msg)
            role = msg.get("role") if isinstance(msg, dict) else "user"

            if role == "user" and content:
                # Check if this looks like an answer to our specific questions
                is_name_answer = any(phrase in content.lower() for phrase in ["my name is", "i'm", "i am", "name is"])
                is_units_answer = re.search(r'^\d+', content.strip()) and len(content.split()) < 5
                is_short_answer = len(content.split()) < 3

                # If it's not a simple answer to our questions, use it as the energy query
                if not (is_name_answer or is_units_answer or is_short_answer):
                    energy_query = content
                    state["energy_query"] = energy_query
                    break

        if not energy_query:
            response = f"Great! Now, {user_name}, what energy-related question or concern would you like help with?"
            state["messages"] = state.get("messages", []) + [{"role": "assistant", "content": response}]
            return state
    
    # All fields collected
    state["all_fields_collected"] = True
    
    # Store in Supabase
    try:
        store_conversation_data(
            user_name=state["user_name"],
            monthly_units=state["monthly_units"],
            energy_query=state["energy_query"],
            category=category
        )
    except Exception as e:
        print(f"Error storing data: {e}")
    
    # Trigger webhook
    try:
        webhook_payload = {
            "user_name": state["user_name"],
            "monthly_units": state["monthly_units"],
            "energy_query": state["energy_query"],
            "category": category
        }
        send_webhook(webhook_payload)
    except Exception as e:
        print(f"Error sending webhook: {e}")
    
    # Generate final response
    category_display = category.replace("_agent", "").replace("_", " ").title()
    response = f"Thank you, {user_name}! I've received your information:\n\n"
    response += f"- Monthly Units: {state['monthly_units']}\n"
    response += f"- Category: {category_display}\n"
    response += f"- Query: {state['energy_query']}\n\n"
    response += "Your information has been processed and sent to our energy team. They will get back to you soon with personalized advice!"
    
    state["messages"] = state.get("messages", []) + [{"role": "assistant", "content": response}]
    return state


def should_continue(state: ConversationState) -> Literal["home_energy_agent", "high_consumption_agent", "renewable_energy_agent"]:
    """Route to appropriate agent based on category"""
    category = state.get("category")
    if category == "high_consumption_agent":
        return "high_consumption_agent"
    elif category == "renewable_energy_agent":
        return "renewable_energy_agent"
    else:
        return "home_energy_agent"


# Build the graph
workflow = StateGraph(ConversationState)

# Add nodes
workflow.add_node("start", start_node)
workflow.add_node("router", router_node)
workflow.add_node("home_energy_agent", home_energy_node)
workflow.add_node("high_consumption_agent", high_consumption_node)
workflow.add_node("renewable_energy_agent", renewable_energy_node)

# Add edges
workflow.set_entry_point("start")
workflow.add_edge("start", "router")
workflow.add_conditional_edges(
    "router",
    should_continue,
    {
        "home_energy_agent": "home_energy_agent",
        "high_consumption_agent": "high_consumption_agent",
        "renewable_energy_agent": "renewable_energy_agent"
    }
)
workflow.add_edge("home_energy_agent", END)
workflow.add_edge("high_consumption_agent", END)
workflow.add_edge("renewable_energy_agent", END)

# Compile the graph
app = workflow.compile()


async def process_message(user_message: str, state: ConversationState) -> str:
    """Process a user message through the LangGraph workflow"""
    try:
        # Create initial state for workflow (copy current state)
        workflow_state = dict(state)

        # Run the workflow
        result = app.invoke(workflow_state)

        # Update the original state with workflow results
        # Only update fields that the workflow modified
        for key, value in result.items():
            if key != "messages":  # Messages are handled separately
                state[key] = value

        # Add any new messages from the workflow to the state
        if "messages" in result:
            workflow_messages = result["messages"]
            # Find messages that aren't already in the state
            existing_message_count = len(state.get("messages", []))
            if len(workflow_messages) > existing_message_count:
                new_messages = workflow_messages[existing_message_count:]
                state["messages"].extend(new_messages)

        # Get the last assistant message
        messages = state.get("messages", [])
        if messages:
            # Find the last assistant message
            for msg in reversed(messages):
                if isinstance(msg, dict) and msg.get("role") == "assistant":
                    return msg.get("content", "I'm here to help with your energy questions!")

        return "I'm here to help with your energy questions!"
    except Exception as e:
        print(f"Error in process_message: {e}")
        return "I'm sorry, I encountered an error. Please try again."
