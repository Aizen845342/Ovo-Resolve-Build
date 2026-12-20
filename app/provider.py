import os
from dotenv import load_dotenv
from adaption import Adaption

load_dotenv()

api_key = os.getenv("ADAPTION_API_KEY")

client = Adaption(api_key=api_key)
def ask_Ai(prompt: str) -> str:
    response = client.responses.create(
         model="qwen3.5-397b",
        input=prompt
    )
    return response.output_text
\
    