"""
01_tracing_basic.py
-------------------
@traceable 데코레이터를 사용한 기본 트레이싱 예제.
GOOGLE_API_KEY 발급: https://aistudio.google.com/app/apikey
"""

import time
from dotenv import load_dotenv
from langsmith import traceable
from google import genai
from google.genai import errors

load_dotenv()

client = genai.Client()


def call_with_retry(model: str, contents: str, max_retries: int = 3) -> str:
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(model=model, contents=contents)
            return response.text
        except errors.ClientError as e:
            code = e.code if hasattr(e, "code") else getattr(e, "status_code", None)
            if code == 429 and attempt < max_retries - 1:
                wait = 15 * (attempt + 1)
                print(f"⏳ 요청 한도 초과. {wait}초 후 재시도합니다... ({attempt + 1}/{max_retries})")
                time.sleep(wait)
            else:
                raise


@traceable
def call_llm(user_message: str) -> str:
    return call_with_retry(model="gemini-2.0-flash", contents=user_message)


if __name__ == "__main__":
    result = call_llm("LangSmith가 뭔가요? 한 문장으로 설명해주세요.")
    print(result)
    print("\n✅ LangSmith 대시보드에서 트레이스를 확인하세요: https://smith.langchain.com")