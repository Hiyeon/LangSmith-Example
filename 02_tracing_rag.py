"""
02_tracing_rag.py
-----------------
RAG 파이프라인 중첩 트레이싱 예제.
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


@traceable(name="문서 검색")
def retrieve_docs(query: str) -> list[str]:
    return [
        "LangSmith는 LLM 애플리케이션의 트레이싱, 평가, 모니터링 플랫폼입니다.",
        "LangChain이 워크플로 구축을 돕는다면, LangSmith는 그 워크플로를 관찰합니다.",
    ]


@traceable(name="답변 생성")
def generate_answer(query: str, docs: list[str]) -> str:
    context = "\n".join(docs)
    prompt = f"다음 문서를 참고해서 답변하세요:\n{context}\n\n질문: {query}"
    return call_with_retry(model="gemini-2.0-flash", contents=prompt)


@traceable(name="RAG 파이프라인")
def rag_pipeline(query: str) -> str:
    docs = retrieve_docs(query)
    return generate_answer(query, docs)


if __name__ == "__main__":
    query = "LangSmith 트레이싱은 어떻게 작동하나요?"
    answer = rag_pipeline(query)
    print(f"질문: {query}")
    print(f"답변: {answer}")
    print("\n✅ 대시보드에서 RAG 파이프라인 트리 구조를 확인하세요: https://smith.langchain.com")