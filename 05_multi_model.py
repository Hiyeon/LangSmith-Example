"""
05_multi_model.py
-----------------
Gemini 1.5 Flash vs 2.0 Flash 모델 비교 예제.
03_evaluation.py 실행 후 사용하세요.
"""

import time
from dotenv import load_dotenv
from langsmith import Client, traceable
from langsmith.evaluation import evaluate
from google import genai
from google.genai import errors

load_dotenv()

ls_client = Client()
gemini_client = genai.Client()

DATASET_NAME = "고객응대 QA 테스트셋 v1"


def call_with_retry(model: str, contents: str, max_retries: int = 3) -> str:
    for attempt in range(max_retries):
        try:
            response = gemini_client.models.generate_content(model=model, contents=contents)
            return response.text
        except errors.ClientError as e:
            code = e.code if hasattr(e, "code") else getattr(e, "status_code", None)
            if code == 429 and attempt < max_retries - 1:
                wait = 15 * (attempt + 1)
                print(f"⏳ 요청 한도 초과. {wait}초 후 재시도합니다... ({attempt + 1}/{max_retries})")
                time.sleep(wait)
            else:
                raise


@traceable(name="Gemini 1.5 Flash")
def chatbot_flash15(inputs: dict) -> dict:
    try:
        answer = call_with_retry(model="gemini-1.5-flash", contents=inputs["question"])
    except Exception as e:
        print(f"⚠️ 호출 실패: {e}")
        answer = ""
    return {"answer": answer}


@traceable(name="Gemini 2.0 Flash")
def chatbot_flash20(inputs: dict) -> dict:
    try:
        answer = call_with_retry(model="gemini-2.0-flash", contents=inputs["question"])
    except Exception as e:
        print(f"⚠️ 호출 실패: {e}")
        answer = ""
    return {"answer": answer}


def contains_answer(outputs: dict, reference_outputs: dict) -> dict:
    reference = reference_outputs.get("answer", "")
    output = outputs.get("answer", "")
    keywords = [w for w in reference.split() if len(w) > 1]
    matched = sum(1 for kw in keywords if kw in output)
    score = matched / len(keywords) if keywords else 0
    return {"key": "contains_answer", "score": round(score, 2)}


if __name__ == "__main__":
    if not ls_client.has_dataset(dataset_name=DATASET_NAME):
        print(f"❌ 데이터셋 '{DATASET_NAME}'이 없습니다. 먼저 03_evaluation.py를 실행하세요.")
        exit(1)

    print("🔬 Gemini 1.5 Flash 실험 실행 중...")
    evaluate(chatbot_flash15, data=DATASET_NAME, evaluators=[contains_answer], experiment_prefix="gemini-1.5-flash")

    print("🔬 Gemini 2.0 Flash 실험 실행 중...")
    evaluate(chatbot_flash20, data=DATASET_NAME, evaluators=[contains_answer], experiment_prefix="gemini-2.0-flash")

    print("\n✅ 대시보드에서 두 모델 점수를 나란히 비교해보세요: https://smith.langchain.com")