from fastapi import FastAPI
from pydantic import BaseModel
import random
import json

app = FastAPI()

with open("outfit_db.json", "r", encoding="utf-8") as f:
    raw = json.load(f)

OUTFIT_DB = {tuple(k.split("|")): v for k, v in raw.items()}

MOODS = ["깔끔하게", "편하게", "힙하게"]
DEFAULT_OUTFITS = [
    {"top": "화이트 티셔츠", "bottom": "블루 데님", "shoes": "흰 스니커즈",
     "label": "만능 데일리룩", "comment": "어떤 날이든 이 코디는 절대 안 실패해요 👍"},
    {"top": "오버핏 맨투맨", "bottom": "와이드 팬츠", "shoes": "슬립온",
     "label": "편안한 베이직", "comment": "오늘도 무탈하게, 편하게 🙆"},
]

class OutfitInput(BaseModel):
    weather: str
    schedule: str
    mood: str

@app.post("/recommend")
def recommend(data: OutfitInput):
    mood = data.mood
    if mood == "아무래도 좋아":
        mood = random.choice(MOODS)

    key = (data.weather, data.schedule, mood)
    candidates = OUTFIT_DB.get(key, DEFAULT_OUTFITS)
    result = random.choice(candidates)

    return {
        "top": result["top"],
        "bottom": result["bottom"],
        "shoes": result["shoes"],
        "label": result["label"],
        "comment": result["comment"],
        "weather": data.weather,
        "schedule": data.schedule,
        "mood": mood,
    }