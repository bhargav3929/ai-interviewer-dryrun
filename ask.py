# Ask a question typed after the script name.
import sys
from google import genai
from config import GEMINI_API_KEY
if len(sys.argv) < 2:
    raise SystemExit('Usage: python ask.py "Your question"')
# Set up Gemini using the key loaded from .env.
client = genai.Client(api_key=GEMINI_API_KEY)
# Send the question to the model.
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=" ".join(sys.argv[1:]),
)
# Print Gemini's answer.
print(response.text)
