import json
import os
from datetime import date, datetime

from dotenv import load_dotenv
from groq import Groq

load_dotenv()  # reads GROQ_API_KEY from .env
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = "openai/gpt-oss-20b"

RULES = """You turn a household planning command into JSON.
Today is {today} ({weekday}).
Return only JSON with these keys:
- "description": short task name
- "date": YYYY-MM-DD
- "time": HH:MM in 24-hour time, or null if none given
- "task_type": one of "appointment", "meal", "chore", "study", "other"
- "subtasks": a list of 3 to 5 objects, each with "step" and "when" (like "2h before")
"""


def parse_command(command):
    today = date.today()
    rules = RULES.format(today=today.isoformat(), weekday=today.strftime("%A"))

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": rules},
            {"role": "user", "content": command},
        ],
        response_format={"type": "json_object"},
    )
    text = response.choices[0].message.content
    return json.loads(text)


MED_RULES = """You read a note about medicine given to someone and return JSON.
Right now it is {now} ({weekday}).
Return only JSON with these keys:
- "medicine": the medicine name
- "amount": the amount as written (like "5 ml"), or null if not given
- "given_at": "YYYY-MM-DD HH:MM" in 24-hour time; use the current time if no time is given
Only record what the note says. Never suggest a dose.
"""


def parse_med_log(note):
    now = datetime.now()
    rules = MED_RULES.format(now=now.strftime("%Y-%m-%d %H:%M"), weekday=now.strftime("%A"))

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": rules},
            {"role": "user", "content": note},
        ],
        response_format={"type": "json_object"},
    )
    text = response.choices[0].message.content
    return json.loads(text)