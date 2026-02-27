import httpx
import os
from dotenv import load_dotenv

load_dotenv()
key = os.getenv('GROQ_API_KEY')

if not key:
    print("ERROR: GROQ_API_KEY is empty or missing in .env file!")
else:
    print(f"Key loaded: {key[:10]}...")
    try:
        r = httpx.post(
            'https://api.groq.com/openai/v1/chat/completions',
            headers={
                'Authorization': f'Bearer {key}',
                'Content-Type': 'application/json'
            },
            json={
                'model': 'llama-3.3-70b-versatile',
                'messages': [{'role': 'user', 'content': 'Say OK'}],
                'max_tokens': 5
            },
            timeout=30
        )
        print(f"Status: {r.status_code}")
        print(f"Response: {r.text[:300]}")
    except Exception as e:
        print(f"Error: {e}")
