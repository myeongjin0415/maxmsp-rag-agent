# 🎹 MaxMSP 9 RAG Agent

Max 9 공식 문서 기반 AI 어시스턴트. RAG(Retrieval-Augmented Generation)를 활용하여 정확한 Max/MSP 정보를 제공합니다.

## 🎯 문제 정의

MaxMSP 9에는 많은 새 기능이 추가되었지만, 인터넷과 포럼의 정보는 대부분 Max 8 이하 버전에 대한 것입니다. 이로 인해 일반 LLM이 Max 9 프로그래밍에 대해 부정확한 답변을 제공하는 문제가 있습니다.

## 💡 해결책

1. **크롤링**: Cycling '74 공식 문서 수집
2. **인덱싱**: 벡터 데이터베이스에 저장
3. **검색**: 질문과 관련된 문서 검색
4. **생성**: GPT를 활용한 정확한 답변 생성

## ✨ 주요 기능

- 🔍 공식 문서 기반 RAG 응답
- 🌐 한글/영어 지원
- 💬 대화 히스토리 유지
- 📚 출처 표시
- 🎨 Streamlit 웹 UI

## 📁 프로젝트 구조

```
maxmsp-rag-agent/
├── config/
│   └── settings.py          # 설정 관리
├── data/
│   ├── raw/                  # 크롤링된 문서
│   ├── processed/            # 청킹된 데이터
│   └── vectordb/             # ChromaDB
├── src/
│   ├── crawler/              # 웹 크롤러
│   ├── processing/           # 텍스트 처리 & 임베딩
│   ├── retrieval/            # 벡터 검색
│   ├── llm/                  # GPT 연동
│   └── agent/                # RAG 에이전트
├── frontend/
│   └── app.py                # Streamlit UI
└── scripts/
    ├── crawl_docs.py         # 크롤링 실행
    ├── build_index.py        # 인덱스 빌드
    └── run_app.py            # 앱 실행
```

## 🚀 시작하기

### 1. 환경 설정

```bash
# 가상환경 생성
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt
```

### 2. API 키 설정

```bash
# .env 파일 생성
cp .env.example .env

# .env 파일 편집하여 API 키 입력
OPENAI_API_KEY=your-api-key-here
```

### 3. 문서 크롤링

```bash
python scripts/crawl_docs.py --version max9 --max-pages 200
```

### 4. 벡터 인덱스 빌드

```bash
python scripts/build_index.py
```

### 5. 앱 실행

```bash
python scripts/run_app.py
```

브라우저에서 http://localhost:8501 접속

## 📖 사용 예시

### 한국어
```
Q: Max 9에서 새로 추가된 기능은?
Q: OSC 기능 사용법을 알려줘
Q: jit.geom 오브젝트는 뭐야?
```

### English
```
Q: What's new in Max 9?
Q: How do I use param.osc?
Q: Explain Jitter Geometry objects
```

## 🛠️ 기술 스택

| 구성요소 | 기술 |
|---------|------|
| 크롤링 | BeautifulSoup, Requests |
| 임베딩 | OpenAI text-embedding-3-small |
| 벡터DB | ChromaDB |
| LLM | GPT-4o-mini |
| 프론트엔드 | Streamlit |

## 📝 설정 옵션

`.env` 파일에서 설정 가능:

```env
OPENAI_API_KEY=your-key          # 필수
LLM_MODEL=gpt-4o-mini            # 또는 gpt-4o
EMBEDDING_MODEL=text-embedding-3-small
CHROMA_PERSIST_DIR=./data/vectordb
COLLECTION_NAME=maxmsp_docs
```

## 🙏 참고

- [Cycling '74](https://cycling74.com) - MaxMSP 개발사
- [OpenAI](https://openai.com) - GPT & Embeddings API
- [ChromaDB](https://www.trychroma.com) - 벡터 데이터베이스
- [Streamlit](https://streamlit.io) - 웹 UI 프레임워크
