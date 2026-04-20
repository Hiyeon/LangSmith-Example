"""
03_evaluation.py
----------------
데이터셋 생성 및 평가 실험 예제.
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
            # status_code가 아니라 code 필드로 확인
            code = e.code if hasattr(e, "code") else getattr(e, "status_code", None)
            if code == 429 and attempt < max_retries - 1:
                wait = 15 * (attempt + 1)  # 15초, 30초, 45초
                print(f"⏳ 요청 한도 초과. {wait}초 후 재시도합니다... ({attempt + 1}/{max_retries})")
                time.sleep(wait)
            else:
                raise


def create_dataset() -> None:
    if ls_client.has_dataset(dataset_name=DATASET_NAME):
        print(f"📂 데이터셋 '{DATASET_NAME}' 이 이미 존재합니다. 건너뜁니다.")
        return

    dataset = ls_client.create_dataset(
        dataset_name=DATASET_NAME,
        description="고객 응대 챗봇 평가용 QA 데이터셋",
    )
    inputs = [
        {"question": "환불 기간이 얼마나 되나요?"},
        {"question": "배송은 얼마나 걸리나요?"},
        {"question": "해외 배송도 되나요?"},
    ]
    outputs = [
        {"answer": "구매 후 30일 이내 환불 가능합니다."},
        {"answer": "영업일 기준 3~5일 소요됩니다."},
        {"answer": "현재 국내 배송만 지원합니다."},
    ]
    ls_client.create_examples(inputs=inputs, outputs=outputs, dataset_id=dataset.id)
    print(f"✅ 데이터셋 '{DATASET_NAME}' 생성 완료 ({len(inputs)}개 예시)")


@traceable
def chatbot(inputs: dict) -> dict:
    try:
        answer = call_with_retry(model="gemini-2.0-flash", contents=inputs["question"])
    except Exception as e:
        # 재시도 후에도 실패하면 빈 문자열로 대체 (평가 함수 KeyError 방지)
        print(f"⚠️ chatbot 호출 실패: {e}")
        answer = ""
    return {"answer": answer}


def exact_match(outputs: dict, reference_outputs: dict) -> dict:
    answer = outputs.get("answer", "")
    reference = reference_outputs.get("answer", "")
    return {"key": "exact_match", "score": int(answer.strip() == reference.strip())}


def contains_answer(outputs: dict, reference_outputs: dict) -> dict:
    reference = reference_outputs.get("answer", "")
    output = outputs.get("answer", "")
    keywords = [w for w in reference.split() if len(w) > 1]
    matched = sum(1 for kw in keywords if kw in output)
    score = matched / len(keywords) if keywords else 0
    return {"key": "contains_answer", "score": round(score, 2)}


if __name__ == "__main__":
    create_dataset()
    print("\n🔬 평가 실험을 실행합니다...")
    evaluate(
        chatbot,
        data=DATASET_NAME,
        evaluators=[exact_match, contains_answer],
        experiment_prefix="gemini-2.0-flash-baseline",
    )
    print("\n✅ 실험 완료. 결과를 확인하세요: https://smith.langchain.com")