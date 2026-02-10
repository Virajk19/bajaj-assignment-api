from fastapi import FastAPI, HTTPException
from typing import List
from math import gcd
from functools import reduce
import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI()

OFFICIAL_EMAIL = "veeraj2399.be23@chitkara.edu.in"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

print("API KEY LOADED:", GEMINI_API_KEY)


# -----------------------------------
# HEALTH CHECK ENDPOINT
# -----------------------------------

@app.get("/health")
def health_check():
    return {
        "is_success": True,
        "official_email": OFFICIAL_EMAIL
    }


# -----------------------------------
# UTILITY FUNCTIONS
# -----------------------------------

def generate_fibonacci(n: int):
    if not isinstance(n, int) or n < 0:
        raise HTTPException(status_code=400, detail="Invalid input for fibonacci")

    if n == 0:
        return []

    if n == 1:
        return [0]

    sequence = [0, 1]
    for i in range(2, n):
        sequence.append(sequence[i - 1] + sequence[i - 2])

    return sequence


def filter_primes(numbers: List[int]):

    if not numbers:
        raise HTTPException(status_code=400, detail="List cannot be empty")

    def is_prime(num):
        if not isinstance(num, int):
            return False
        if num < 2:
            return False
        for i in range(2, int(num ** 0.5) + 1):
            if num % i == 0:
                return False
        return True

    return [num for num in numbers if is_prime(num)]


def calculate_hcf(numbers: List[int]):

    if not numbers:
        raise HTTPException(status_code=400, detail="List cannot be empty")

    return reduce(gcd, numbers)


def calculate_lcm(numbers: List[int]):

    if not numbers:
        raise HTTPException(status_code=400, detail="List cannot be empty")

    def lcm(a, b):
        return abs(a * b) // gcd(a, b)

    return reduce(lcm, numbers)
def get_ai_response(question: str):

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise HTTPException(status_code=500, detail="API key not configured")

    url = "https://api.openai.com/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "user", "content": question + " Answer in one word only."}
        ]
    }

    response = requests.post(url, headers=headers, json=payload)

    if response.status_code != 200:
        print("OpenAI Error:", response.text)
        raise HTTPException(status_code=500, detail="AI service error")

    result = response.json()

    return result["choices"][0]["message"]["content"].strip()

# -----------------------------------
# MAIN POST ENDPOINT
# -----------------------------------

@app.post("/bfhl")
def process_request(payload: dict):

    if len(payload.keys()) != 1:
        raise HTTPException(status_code=400, detail="Only one key allowed")

    key = list(payload.keys())[0]
    value = payload[key]

    try:

        if key == "fibonacci":
            data = generate_fibonacci(value)

        elif key == "prime":
            if not isinstance(value, list):
                raise HTTPException(status_code=400, detail="Invalid input for prime")
            data = filter_primes(value)

        elif key == "hcf":
            if not isinstance(value, list):
                raise HTTPException(status_code=400, detail="Invalid input for hcf")
            data = calculate_hcf(value)

        elif key == "lcm":
            if not isinstance(value, list):
                raise HTTPException(status_code=400, detail="Invalid input for lcm")
            data = calculate_lcm(value)

        elif key == "AI":
            if not isinstance(value, str):
                raise HTTPException(status_code=400, detail="Invalid input for AI")
            data = get_ai_response(value)

        else:
            raise HTTPException(status_code=400, detail="Invalid key provided")

        return {
            "is_success": True,
            "official_email": OFFICIAL_EMAIL,
            "data": data
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")