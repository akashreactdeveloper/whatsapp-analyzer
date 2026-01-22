from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
import re
import uuid
from collections import defaultdict

# In-memory storage (no MongoDB needed)
chat_storage = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    yield
    # Shutdown
    chat_storage.clear()


app = FastAPI(title="WhatsApp Chat Analyzer", lifespan=lifespan)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def parse_whatsapp_chat(content: str) -> dict:
    """Parse WhatsApp chat export file and extract messages and join events."""
    messages = []
    join_events = []

    # Pattern for regular messages: M/DD/YY, H:MM AM/PM - User: Message
    message_pattern = r'(\d{1,2}/\d{1,2}/\d{2,4}),\s*(\d{1,2}:\d{2}(?::\d{2})?\s*[APap][Mm]?)\s*-\s*([^:]+):\s*(.*)'

    # Pattern for system messages (no colon after user): M/DD/YY, H:MM AM/PM - System message
    system_pattern = r'(\d{1,2}/\d{1,2}/\d{2,4}),\s*(\d{1,2}:\d{2}(?::\d{2})?\s*[APap][Mm]?)\s*-\s*(.*)'

    lines = content.split('\n')

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # First try to match regular message pattern (with colon after user)
        match = re.match(message_pattern, line)
        if match:
            date_str, time_str, user, message = match.groups()
            user = user.strip()

            # Skip media messages
            if '<Media omitted>' in message:
                continue

            # Skip "This message was deleted"
            if 'This message was deleted' in message:
                continue

            messages.append({
                'date': date_str,
                'time': time_str,
                'user': user,
                'message': message
            })
        else:
            # Try system message pattern (for join events, etc.)
            match = re.match(system_pattern, line)
            if match:
                date_str, time_str, content_text = match.groups()
                content_text = content_text.strip()

                # Check for join events: "user joined using this group's invite link"
                if 'joined using this group' in content_text.lower():
                    # Extract user from "user joined using this group's invite link"
                    user = content_text.split(' joined')[0].strip()
                    join_events.append({
                        'date': date_str,
                        'time': time_str,
                        'user': user
                    })

    return {
        'messages': messages,
        'join_events': join_events
    }


def parse_date(date_str: str) -> datetime:
    """Parse date string to datetime object. Supports M/D/YY format (US style)."""
    formats = [
        '%m/%d/%y',   # 3/30/21
        '%m/%d/%Y',   # 3/30/2021
        '%d/%m/%y',   # 30/3/21
        '%d/%m/%Y',   # 30/3/2021
        '%Y-%m-%d',   # 2021-03-30
    ]

    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue

    # Default fallback
    return datetime.now()


def analyze_chat(parsed_data: dict) -> dict:
    """Analyze chat messages and generate statistics."""
    messages = parsed_data['messages']
    join_events = parsed_data['join_events']

    if not messages and not join_events:
        return {
            'chart_data': [],
            'active_4_days_users': [],
            'total_messages': 0,
            'total_users': 0
        }

    # Get all dates from messages and join events to find the max date
    all_dates = []
    for msg in messages:
        all_dates.append(parse_date(msg['date']).date())
    for join in join_events:
        all_dates.append(parse_date(join['date']).date())

    if not all_dates:
        return {
            'chart_data': [],
            'active_4_days_users': [],
            'total_messages': 0,
            'total_users': 0
        }

    max_date = max(all_dates)

    # Use the last 7 days from the max date in the chat
    last_7_days = [(max_date - timedelta(days=i)) for i in range(6, -1, -1)]
    last_7_days_set = set(last_7_days)

    # Track daily active users (users who SENT messages)
    daily_active = defaultdict(set)
    user_active_days = defaultdict(set)
    all_users = set()

    for msg in messages:
        msg_date = parse_date(msg['date']).date()
        user = msg['user']
        all_users.add(user)

        # Track active users per day (only in last 7 days)
        if msg_date in last_7_days_set:
            daily_active[msg_date].add(user)
            user_active_days[user].add(msg_date)

    # Track daily joined users (users who JOINED the group)
    daily_joined = defaultdict(set)

    for join in join_events:
        join_date = parse_date(join['date']).date()
        user = join['user']
        all_users.add(user)

        # Track joins per day (only in last 7 days)
        if join_date in last_7_days_set:
            daily_joined[join_date].add(user)

    # Build response data
    chart_data = []
    for day in last_7_days:
        chart_data.append({
            'date': day.strftime('%Y-%m-%d'),
            'display_date': day.strftime('%d %b'),
            'active_users': len(daily_active[day]),
            'new_users': len(daily_joined[day])
        })

    # Find users active for 4+ days in last 7 days
    active_4_days_users = [
        user for user, days in user_active_days.items()
        if len(days) >= 4
    ]

    return {
        'chart_data': chart_data,
        'active_4_days_users': sorted(active_4_days_users),
        'total_messages': len(messages),
        'total_users': len(all_users)
    }


@app.get("/")
async def root():
    return {"message": "WhatsApp Chat Analyzer API"}


@app.post("/api/upload")
async def upload_chat(file: UploadFile = File(...)):
    """Upload and analyze WhatsApp chat file."""
    if not file.filename.endswith('.txt'):
        raise HTTPException(status_code=400, detail="Please upload a .txt file")

    try:
        content = await file.read()
        content = content.decode('utf-8', errors='ignore')

        # Parse messages and join events
        parsed_data = parse_whatsapp_chat(content)

        if not parsed_data['messages'] and not parsed_data['join_events']:
            raise HTTPException(status_code=400, detail="No valid messages found in the file")

        # Analyze chat
        analysis = analyze_chat(parsed_data)

        # Store in memory
        chat_id = str(uuid.uuid4())
        chat_storage[chat_id] = {
            'filename': file.filename,
            'uploaded_at': datetime.now().isoformat(),
            'parsed_data': parsed_data,
            'analysis': analysis
        }

        return {
            'success': True,
            'chat_id': chat_id,
            'analysis': analysis
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/analysis/{chat_id}")
async def get_analysis(chat_id: str):
    """Get analysis for a specific chat."""
    if chat_id not in chat_storage:
        raise HTTPException(status_code=404, detail="Chat not found")

    return {
        'success': True,
        'analysis': chat_storage[chat_id]['analysis']
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
