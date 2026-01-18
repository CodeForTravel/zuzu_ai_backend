# scripts/list_models.py
from google import genai

GEMINI_API_KEY = "AIzaSyCwM8NVEVQHdwKvQzvC2PxiFTgWHJac43E"

client = genai.Client(api_key=GEMINI_API_KEY)

for m in client.models.list():
    print(m.name)
    # import pdb

    # pdb.set_trace()
