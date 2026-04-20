from groq import Groq
import os
import json
from dotenv import load_dotenv
load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def get_intent(user_query):
    prompt = f"""
You are a stock market intent classifier.

Return ONLY valid JSON. No explanation.

You must:
1. Detect intent: price | fundamentals | compare
2. Extract stock symbols
3. Convert company names to ticker symbols

Mapping examples:
Apple -> AAPL
Microsoft -> MSFT
Tesla -> TSLA
Google -> GOOGL
Amazon -> AMZN

User query:
{user_query}

Return format:
{{
  "intent": "...",
  "symbols": ["..."]
}}
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": "You are a strict JSON generator."},
            {"role": "user", "content": prompt}
        ]
    )

    import re
    import json

    content = response.choices[0].message.content

    print("RAW LLM OUTPUT:", content)
    # extract JSON safely
    match = re.search(r"\{.*\}", content, re.DOTALL)

    if match:
        try:
            return json.loads(match.group())
        except:
            pass

    return {
        "intent": "unknown",
        "symbols": []
    }
    
if __name__ == "__main__":
    print(get_intent("Compare Apple and Microsoft"))
    