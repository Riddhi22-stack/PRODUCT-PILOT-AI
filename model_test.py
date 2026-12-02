import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
print("API key loaded:", bool(api_key))

if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError("GOOGLE_API_KEY is missing. Check your .env file.")

llm=ChatGoogleGenerativeAI(
    model="gemini-3.8-flash",
    temperature=0.2
)

question="""
You are an AI product manager for ProductPilotAI,
an e-commerce platform.

Customers complain that delivery updates are inaccurate.
Suggest three practical product improvements.
Keep the answer concise.
"""

response=llm.invoke(question)

print(response.content)