import os
from supabase import create_client, Client
from typing import Optional

_supabase: Optional[Client] = None


def get_supabase_client() -> Client:
    """Get or create Supabase client"""
    global _supabase
    if _supabase is None:
        supabase_url = os.getenv("SUPABASE_URL")
        supabase_key = os.getenv("SUPABASE_KEY")
        
        if not supabase_url or not supabase_key:
            raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set in environment variables")
        
        _supabase = create_client(supabase_url, supabase_key)
    
    return _supabase


def store_conversation_data(user_name: str, monthly_units: int, energy_query: str, category: str):
    """Store conversation data in Supabase"""
    try:
        supabase = get_supabase_client()
        
        data = {
            "user_name": user_name,
            "monthly_units": monthly_units,
            "energy_query": energy_query,
            "category": category
        }
        
        result = supabase.table("energy_conversations").insert(data).execute()
        return result
    except Exception as e:
        print(f"Error storing conversation data: {e}")
        # Don't raise - allow workflow to continue even if storage fails
        raise
