import sys
from groq import Groq
from config import GROQ_API_KEY

# Read the question typed after the script name.
if len(sys.argv) < 2:
    raise SystemExit('Usage: python ask.py "Your question"')
# Connect to Groq with the key from .env.
client = Groq(api_key=GROQ_API_KEY)
# Ask the model and print its answer.
response = client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[{"role": "user", "content": " ".join(sys.argv[1:])}],
)
print(response.choices[0].message.content)
