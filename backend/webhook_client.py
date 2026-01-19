import os
import httpx
from typing import Dict, Any


def send_webhook(payload: Dict[str, Any]):
    """Send webhook with structured data (synchronous for LangGraph)"""
    webhook_url = os.getenv("WEBHOOK_URL")

    if not webhook_url:
        print("Warning: WEBHOOK_URL not set, skipping webhook")
        return

    print(f"Sending webhook to: {webhook_url}")
    print(f"Payload: {payload}")

    try:
        with httpx.Client() as client:
            response = client.post(
                webhook_url,
                json=payload,
                timeout=10.0
            )
            response.raise_for_status()
            print(f"Webhook sent successfully: {response.status_code}")
            print(f"Response: {response.text[:200]}...")
    except Exception as e:
        print(f"Error sending webhook: {e}")
        print("Make sure your relay/webhook endpoint is running and accessible")
        # Don't raise - allow workflow to continue even if webhook fails
