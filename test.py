import os
import sys

from dotenv import load_dotenv
from langchain_community.chat_models import ChatOpenAI
from openai import APIConnectionError, APIStatusError, AuthenticationError


load_dotenv()


def main():
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        print("Error: OPENROUTER_API_KEY is not set in .env")
        return

    llm = ChatOpenAI(
        openai_api_key=api_key,
        openai_api_base="https://openrouter.ai/api/v1",
        model_name="openai/gpt-oss-20b:free",
        temperature=0.2,
        max_tokens=512,
        request_timeout=60,
        default_headers={
            "HTTP-Referer": "http://localhost:8000",
            "X-Title": "RAG-App",
        },
    )

    question = " ".join(sys.argv[1:]).strip()
    if not question:
        print("Error: no question provided.")
        print('Usage: python test.py "what is the use GPU in AI"')
        return

    try:
        response = llm.invoke(question)
        print("\nResponse:")
        print(response.content)
    except AuthenticationError:
        print("Error: OpenRouter authentication failed.")
        print("Your OPENROUTER_API_KEY is missing, invalid, expired, or linked to a different account.")
    except APIConnectionError:
        print("Error: Could not connect to OpenRouter.")
        print("Check your internet connection, firewall, VPN, or proxy settings.")
    except APIStatusError as exc:
        print(f"Error: OpenRouter returned HTTP {exc.status_code}.")
        print(str(exc))
    except Exception as exc:
        print("Error: Unexpected failure while calling the LLM.")
        print(str(exc))


if __name__ == "__main__":
    main()
