"""
Simple test webhook server for development
Run this to test webhook functionality: python test_webhook_server.py
"""
from fastapi import FastAPI, Request
from pydantic import BaseModel
import uvicorn

app = FastAPI()


class WebhookPayload(BaseModel):
    user_name: str
    monthly_units: int
    energy_query: str
    category: str


@app.post("/webhook")
async def webhook_endpoint(payload: WebhookPayload, request: Request):
    """Test webhook endpoint"""
    print("\n" + "="*50)
    print("WEBHOOK RECEIVED!")
    print("="*50)
    print(f"User Name: {payload.user_name}")
    print(f"Monthly Units: {payload.monthly_units}")
    print(f"Energy Query: {payload.energy_query}")
    print(f"Category: {payload.category}")
    print("="*50 + "\n")
    
    return {
        "status": "success",
        "message": "Webhook received successfully",
        "data": payload.dict()
    }


if __name__ == "__main__":
    print("Starting test webhook server on http://localhost:8001/webhook")
    print("Set WEBHOOK_URL=http://localhost:8001/webhook in your .env file")
    uvicorn.run(app, host="0.0.0.0", port=8001)
