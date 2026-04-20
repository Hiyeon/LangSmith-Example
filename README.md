# LangSmith 예제 코드

[블로그 포스트](https://hi2world.tistory.com/entry/AI-Agent-LangSmith-%EC%97%90%EC%9D%B4%EC%A0%84%ED%8A%B8%EA%B0%80-%EB%AD%98%ED%95%98%EA%B3%A0-%EC%9E%88%EB%8A%94%EC%A7%80-%EC%96%B4%EB%96%BB%EA%B2%8C-%EB%B3%BC-%EC%88%98-%EC%9E%88%EC%9D%84%EA%B9%8C)의 예제 코드입니다.

## 구조

```
langsmith-examples/
├── 01_tracing_basic.py   # @traceable 기본 사용법
├── 02_tracing_rag.py     # RAG 파이프라인 중첩 트레이싱
├── 03_evaluation.py      # 데이터셋 생성 및 평가 실험
├── 04_llm_as_judge.py    # LLM-as-Judge 평가
├── 05_multi_model.py     # 모델 버전 비교 (Gemini 1.5 vs 2.0)
└── .env.example          # 환경 변수 예시
```

## 설치

```bash
pip install langsmith google-genai python-dotenv
```

## 환경 변수 설정

`.env.example`을 복사해서 `.env`로 만들고 API 키를 채워주세요.

```bash
cp .env.example .env
```

- **LANGSMITH_API_KEY**: https://smith.langchain.com 에서 발급
- **GOOGLE_API_KEY**: https://aistudio.google.com/app/apikey 에서 발급

## 실행 순서

```bash
python 01_tracing_basic.py
python 02_tracing_rag.py
python 03_evaluation.py      # 데이터셋 먼저 생성
python 04_llm_as_judge.py    # 03 실행 후
python 05_multi_model.py     # 03 실행 후, 모델 비교
```

실행 후 [LangSmith 대시보드](https://smith.langchain.com)에서 결과를 확인하세요.
