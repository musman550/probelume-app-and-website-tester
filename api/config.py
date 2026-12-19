import os
from pathlib import Path
import redis
from pymongo import MongoClient

DATA = Path(os.getenv("DATA_DIR", "./data")).resolve()
UPLOADS, SHOTS = DATA / "uploads", DATA / "shots"
for p in (UPLOADS, SHOTS):
    p.mkdir(parents=True, exist_ok=True)

r = redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379/0"), decode_responses=True)
db = MongoClient(os.getenv("MONGO_URL", "mongodb://localhost:27017"))["app_tester"]
BROWSER_URL = os.getenv("BROWSER_URL", "http://localhost:3000")
ANDROID_ADB = os.getenv("ANDROID_ADB", "")
QUEUE = "app_tester:jobs"
