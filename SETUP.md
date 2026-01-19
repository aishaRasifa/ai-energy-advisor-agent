# Setup Guide

## Quick Start

### 1. Backend Setup

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Environment Variables

Create a `.env` file in the `backend` directory:

```env
OPENAI_API_KEY=your_openai_api_key_here
SUPABASE_URL=your_supabase_url_here
SUPABASE_KEY=your_supabase_key_here
WEBHOOK_URL=your_webhook_url_here
```

### 3. Supabase Setup

1. Create a new project at [supabase.com](https://supabase.com)
2. Go to SQL Editor
3. Run the SQL from `backend/supabase_schema.sql`

### 4. Start Backend

```bash
cd backend
uvicorn main:app --reload --port 8000
```

### 5. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

### 6. Test Webhook (Optional)

For testing webhooks locally:

```bash
cd backend
python test_webhook_server.py
```

Then set `WEBHOOK_URL=http://localhost:8001/webhook` in your `.env` file.

## Testing the Application

1. Open `http://localhost:5173` in your browser
2. Start a conversation with the Energy Advisor
3. Try queries like:
   - "My electricity bill is very high" (High Consumption Agent)
   - "I want to install solar panels" (Renewable Energy Agent)
   - "How can I reduce my energy usage?" (Home Energy Agent)

## Troubleshooting

### Backend won't start
- Check that all dependencies are installed: `pip install -r requirements.txt`
- Verify your `.env` file exists and has all required variables
- Check that port 8000 is not already in use

### Frontend can't connect to backend
- Ensure backend is running on port 8000
- Check CORS settings in `backend/main.py`
- Verify the API URL in `frontend/src/App.jsx`

### Supabase connection errors
- Verify your Supabase URL and key are correct
- Ensure the table `energy_conversations` exists (run the SQL schema)
- Check your Supabase project is active

### Webhook not triggering
- Verify `WEBHOOK_URL` is set in `.env`
- Check webhook URL is accessible
- Use the test webhook server for local testing
