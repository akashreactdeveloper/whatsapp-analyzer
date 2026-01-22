# WhatsApp Chat Analyzer

A full-stack application to analyze WhatsApp group chat exports.

## Features

- Upload WhatsApp chat export files (.txt)
- Parse and analyze user activity
- Visualize daily active users and new users (last 7 days)
- Identify users active 4+ days in the last week

## Tech Stack

- **Backend**: Python with FastAPI
- **Frontend**: React with Vite
- **Database**: MongoDB
- **Styling**: Custom CSS (no Bootstrap)

## Setup

### Prerequisites

- Python 3.8+
- Node.js 18+
- MongoDB running on localhost:27017

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Backend runs on http://localhost:8000

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs on http://localhost:5173

## Usage

1. Export your WhatsApp chat (Settings > Chat > Export Chat > Without Media)
2. Open the app in your browser
3. Upload the .txt file
4. View the analytics dashboard

## Sample Data

A sample chat file is included at `sample_chat.txt` for testing.

## API Endpoints

- `POST /api/upload` - Upload and analyze chat file
- `GET /api/analysis/{chat_id}` - Get analysis by ID
