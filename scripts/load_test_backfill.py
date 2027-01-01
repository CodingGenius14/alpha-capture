import os
import random
import time
from datetime import datetime, timezone, timedelta

import httpx
from dotenv import load_dotenv

from config import UNIVERSE


BACKFILL_URL = "http://127.0.0.1:8000/ideas/backfill"
LOADTEST_CONTRIBUTOR_ID = 5
BATCH_SIZE = 1000

load_dotenv()
admin_key = os.environ["ADMIN_KEY"]

def create_one_idea():
    random_delta = timedelta(days=random.randint(1, 30))
    now = datetime.now(timezone.utc) 

    return {
        "contributor_id": LOADTEST_CONTRIBUTOR_ID, 
        "ticker": random.choice(UNIVERSE),
        "direction": random.choice([-1, 1]),
        "horizon_days": random.choice([1, 5, 20]),
        "submitted_at": (now - random_delta).isoformat()
    }


def main():
    ideas = []
    for _ in range(BATCH_SIZE):
        ideas.append(create_one_idea())

    start_time = time.perf_counter()

    response = httpx.post(BACKFILL_URL, json=ideas, headers={"admin-key": admin_key})

    end_time = time.perf_counter()

    elapsed_time = round(end_time - start_time, 2)

    print(response.status_code)
    print(response.json())
    print(f"Seconds: {elapsed_time}")


if __name__ == "__main__":
    main()