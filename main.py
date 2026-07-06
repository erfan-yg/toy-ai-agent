import os 
import argparse
from dotenv import load_dotenv
from openai import OpenAI
from .config import SYSTEM_PROMPT

load_dotenv()



def main():
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if api_key is None:
        raise RuntimeError("API key is not provided")

    clinet = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key
    )

    parser = argparse.ArgumentParser(description="ai agent")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help= "Enable verbose output")

    args = parser.parse_args()

    messages =[
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
        ,{
            "role" : "user",
            "content": args.user_prompt
        }
    ] 


    response =clinet.chat.completions.create(
        model="openrouter/free",
        messages=messages
    )
    if response.usage is None:
        raise RuntimeError("Connection Error, no usage property")
    
    prompt_tokens = response.usage.prompt_tokens
    completion_tokens = response.usage.completion_tokens
    if args.verbose :
        print(f"User prompt: {messages[0].content} \nPrompt tokens: {prompt_tokens}\nResponse tokens: {completion_tokens}")

    print("Model response:\n",response.choices[0].message.content)


if __name__ == "__main__":
    main()
