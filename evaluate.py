import csv
import time
from datetime import date, timedelta

from llm import parse_command

today = date.today()
tomorrow = (today + timedelta(days=1)).isoformat()


def next_weekday(name):
    days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
    ahead = (days.index(name) - today.weekday()) % 7
    if ahead == 0:
        ahead = 7
    return (today + timedelta(days=ahead)).isoformat()


# (command, expected date, expected time, expected type)
CASES = [
    ("Cook dinner on Friday at 7pm", next_weekday("friday"), "19:00", "meal"),
    ("Dentist appointment Monday at 9am", next_weekday("monday"), "09:00", "appointment"),
    ("Study for my stats exam tomorrow at 8pm", tomorrow, "20:00", "study"),
    ("Clean the kitchen Saturday at 10am", next_weekday("saturday"), "10:00", "chore"),
    ("Doctor visit for my daughter Thursday at 2:30pm", next_weekday("thursday"), "14:30", "appointment"),
    ("Meal prep lunches on Sunday at 4pm", next_weekday("sunday"), "16:00", "meal"),
    ("Do laundry tomorrow at 6pm", tomorrow, "18:00", "chore"),
    ("Finish my Python homework Friday at 9pm", next_weekday("friday"), "21:00", "study"),
    ("Bake cookies for daycare Saturday at 1pm", next_weekday("saturday"), "13:00", "meal"),
    ("Vacuum the living room Monday at 7pm", next_weekday("monday"), "19:00", "chore"),
    ("Parent-teacher conference Tuesday at 3:15pm", next_weekday("tuesday"), "15:15", "appointment"),
    ("Read chapter 5 for class Sunday at 8pm", next_weekday("sunday"), "20:00", "study"),
    ("Take out the trash Thursday at 7pm", next_weekday("thursday"), "19:00", "chore"),
    ("Oil change appointment Saturday at 9am", next_weekday("saturday"), "09:00", "appointment"),
    ("Make breakfast for the family tomorrow at 7:30am", tomorrow, "07:30", "meal"),
]

rows = []
for command, exp_date, exp_time, exp_type in CASES:
    try:
        out = parse_command(command)
    except Exception as error:
        print(f"ERROR on '{command}': {error}")
        out = {}

    row = {
        "command": command,
        "expected_date": exp_date, "got_date": out.get("date"),
        "expected_time": exp_time, "got_time": out.get("time"),
        "expected_type": exp_type, "got_type": out.get("task_type"),
    }
    row["date_ok"] = row["got_date"] == exp_date
    row["time_ok"] = row["got_time"] == exp_time
    row["type_ok"] = row["got_type"] == exp_type
    rows.append(row)

    marks = " ".join("OK" if row[k] else "XX" for k in ("date_ok", "time_ok", "type_ok"))
    print(f"{marks}  {command}")
    time.sleep(2)  # stay under Groq's free-tier rate limit

total = len(rows)
for field in ("date_ok", "time_ok", "type_ok"):
    correct = sum(r[field] for r in rows)
    print(f"{field[:-3]:>5} accuracy: {correct}/{total} = {correct / total:.0%}")
all_ok = sum(r["date_ok"] and r["time_ok"] and r["type_ok"] for r in rows)
print(f" fully correct: {all_ok}/{total} = {all_ok / total:.0%}")

with open("eval_results.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
print("Saved eval_results.csv")