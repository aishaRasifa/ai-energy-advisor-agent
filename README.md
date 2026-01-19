# Energy Advisor - AI-Powered Energy Consultation System

A minimal AI-powered Energy Advisor that understands user energy-related queries, routes them to the correct energy agent, collects required details, and sends structured data via webhook.

## Features

- 🤖 **AI-Powered Chat Interface** - Natural language processing for energy queries
- 🎯 **Smart Routing** - Automatically routes queries to appropriate agents:
  - Home Energy Agent (appliances, bills, home usage)
  - High Consumption Agent (very high units, abnormal bills)
  - Renewable Energy Agent (solar, wind, renewable sources)
- 💾 **Data Storage** - Stores conversations in Supabase
- 🔔 **Webhook Integration** - Sends structured data when all fields are collected
- 💬 **Conversational Flow** - Asks one question at a time, collects:
  - User Name
  - Monthly Energy Units
  - Energy Query
  - Category (auto-filled)

## Tech Stack

### Frontend
- React (Vite)
- Simple chat-style UI

### Backend
- Python
- FastAPI
- LangGraph for conversation flow

### Database
- Supabase (Postgres)

## Setup Instructions

### Prerequisites
- Python 3.9+
- Node.js 18+
- Supabase account
- OpenAI API key

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file (copy from `.env.example`):
```bash
cp .env.example .env
```

5. Fill in your environment variables:
```
OPENAI_API_KEY=your_openai_api_key_here
SUPABASE_URL=your_supabase_url_here
SUPABASE_KEY=your_supabase_key_here
WEBHOOK_URL=your_webhook_url_here
```

6. Set up Supabase:
   - Create a new Supabase project
   - Run the SQL from `supabase_schema.sql` in the SQL editor

7. Start the backend server:
```bash
uvicorn main:app --reload --port 8000
```

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:5173`

## API Endpoints

### POST /chat
Send a message to the Energy Advisor.

**Request:**
```json
{
  "message": "string",
  "session_id": "string (optional)"
}
```

**Response:**
```json
{
  "response": "AI reply",
  "session_id": "string"
}
```

### GET /health
Health check endpoint.

## Webhook Payload

When all required fields are collected, the system sends a POST request to the configured webhook URL:

```json
{
  "user_name": "string",
  "monthly_units": number,
  "energy_query": "string",
  "category": "home_energy_agent | high_consumption_agent | renewable_energy_agent"
}
```

## Project Structure

```
energy_agent_project/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── langgraph_workflow.py   # LangGraph conversation flow
│   ├── session_manager.py      # Session management
│   ├── supabase_client.py      # Supabase integration
│   ├── webhook_client.py       # Webhook integration
│   ├── supabase_schema.sql     # Database schema
│   ├── requirements.txt        # Python dependencies
│   └── .env.example            # Environment variables template
├── frontend/
│   ├── src/
│   │   ├── App.jsx             # Main React component
│   │   ├── App.css             # Styles
│   │   ├── main.jsx            # Entry point
│   │   └── index.css           # Global styles
│   ├── package.json            # Node dependencies
│   └── vite.config.js          # Vite configuration
└── README.md                   # This file
```

## Usage

1. Start both backend and frontend servers
2. Open the frontend in your browser
3. Start chatting with the Energy Advisor
4. The system will:
   - Route your query to the appropriate agent
   - Ask for missing information one at a time
   - Store data in Supabase
   - Send webhook when all fields are collected

## Example Queries

- "My electricity bill is very high this month" → High Consumption Agent
- "I want to install solar panels" → Renewable Energy Agent
- "How can I reduce my home energy usage?" → Home Energy Agent

## License

MIT
