
import os
import json
import requests
from dotenv import load_dotenv

from ai.prompts import AI_SYSTEM_PROMPT, AI_RESPONSE_FORMAT

load_dotenv()

GEMINI_URL = (
    "https://generativelanguage.googleapis.com/"
    "v1beta/models/gemini-flash-latest:generateContent"
)


def analyze_problem(description):

    if not description or len(description.strip()) < 10:
        return {
            "success": False,
            "error": "Please enter a detailed problem description."
        }

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return {
            "success": False,
            "error": "AI service is not configured."
        }

    try:
        response = requests.post(
            GEMINI_URL,
            headers={
                "x-goog-api-key": api_key,
                "Content-Type": "application/json"
            },
            json={
                "contents": [{
                    "parts": [{
                        "text": (
                            AI_SYSTEM_PROMPT
                            + "\n\nAnalyze this community problem:\n"
                            + description.strip()
                            + "\n\nReturn JSON in this format:\n"
                            + AI_RESPONSE_FORMAT
                        )
                    }]
                }],
                "generationConfig": {
                    "responseMimeType": "application/json",
                    "temperature": 0.3
                }
            },
            timeout=60
        )

        response.raise_for_status()

        api_data = response.json()
        answer = api_data["candidates"][0]["content"]["parts"][0]["text"]
        result = json.loads(answer)

        required_fields = ["category", "summary", "solutions", "keywords"]

        if not all(field in result for field in required_fields):
            raise ValueError("Incomplete AI response.")

        if not isinstance(result["solutions"], list):
            raise ValueError("Invalid solutions format.")

        if not isinstance(result["keywords"], list):
            raise ValueError("Invalid keywords format.")

        allowed_categories = {
            "Environment",
            "Water Supply",
            "Roads and Transportation",
            "Electricity",
            "Sanitation",
            "Public Safety",
            "Traffic and Parking",
            "Other"
        }

        if result["category"] not in allowed_categories:
            result["category"] = "Other"

        return {
            "success": True,
            "data": result
        }

    except Exception as error:
        print("CivicSolve AI Error:", str(error))

        return {
            "success": False,
            "error": "AI analysis is temporarily unavailable."
        }
