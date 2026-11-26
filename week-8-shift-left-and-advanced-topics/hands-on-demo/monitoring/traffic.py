"""Pretend to be the shop's customers: send quote requests to the API until you press Ctrl+C.

Most requests are valid. About 1 in 10 uses a discount code that doesn't exist, the way real
users mistype codes. Every 5 seconds it prints how the API answered.

    uv run monitoring/traffic.py                         # http://localhost:8000
    uv run monitoring/traffic.py http://<server>:8080    # any other copy of the app
"""

import json
import random
import sys
import time
import urllib.error
import urllib.request
from collections import Counter

BASE_URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
REQUESTS_PER_SECOND = 10

PRODUCTS = [("mug", 1200), ("t-shirt", 2500), ("poster", 900), ("hoodie", 4500)]
VALID_CODES = [None, None, "WELCOME10", "SAVE20"]
TYPO_CODES = ["SAVE50", "WELCOME", "save20"]


def random_basket() -> dict:
    items = [
        {"name": name, "price_cents": price, "quantity": random.randint(1, 3)}
        for name, price in random.sample(PRODUCTS, k=random.randint(1, 3))
    ]
    code = random.choice(TYPO_CODES) if random.random() < 0.1 else random.choice(VALID_CODES)
    return {"items": items, "discount_code": code}


def send_quote() -> str:
    request = urllib.request.Request(
        f"{BASE_URL}/quote",
        data=json.dumps(random_basket()).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return str(response.status)
    except urllib.error.HTTPError as error:  # 4xx and 5xx answers
        return str(error.code)
    except (urllib.error.URLError, ConnectionError, TimeoutError):  # no answer at all
        return "no answer"


def main() -> None:
    print(f"Sending {REQUESTS_PER_SECOND} quotes a second to {BASE_URL}. Ctrl+C to stop.")
    answers = Counter()
    last_report = time.monotonic()
    try:
        while True:
            answers[send_quote()] += 1
            time.sleep(1 / REQUESTS_PER_SECOND)
            if time.monotonic() - last_report >= 5:
                summary = ", ".join(f"{code}: {n}" for code, n in sorted(answers.items()))
                print(f"{time.strftime('%H:%M:%S')}  {summary}")
                answers.clear()
                last_report = time.monotonic()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
