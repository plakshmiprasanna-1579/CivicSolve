
import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

print("Starting CivicSolve Gemini test...", flush=True)

if not api_key:
    print("API KEY NOT FOUND")
else:
    try:
        url = (
            "https://generativelanguage.googleapis.com/"
            "v1beta/models/gemini-flash-latest:generateContent"
        )

        response = requests.post(
            url,
            headers={
                "x-goog-api-key": api_key,
                "Content-Type": "application/json"
            },
            json={
                "contents": [{
                    "parts": [{
                        "text": "Reply only: CivicSolve AI connection successful!"
                    }]
                }]
            },
            timeout=60
        )

        print("HTTP STATUS:", response.status_code)

        if response.ok:
            data = response.json()
            answer = data["candidates"][0]["content"]["parts"][0]["text"]

            print("GEMINI CONNECTION SUCCESSFUL")
            print(answer)
        else:
            print("GEMINI API ERROR:")
            print(response.text)

    except Exception as error:
        print("CONNECTION FAILED:", str(error))
