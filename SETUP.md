# 설치 가이드

## 필수 요구사항

- Python 3.9 이상
- UV 패키지 매니저 (권장) 또는 pip
- Anthropic API 키 또는 OpenAI API 키

## 단계별 설치

### 1. UV 패키지 매니저 설치

UV는 빠르고 효율적인 Python 패키지 관리자입니다.

**macOS/Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows (PowerShell):**
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**또는 pip 사용:**
```bash
pip install uv
```

### 2. 프로젝트 설정

```bash
# 프로젝트 디렉토리로 이동
cd code-coverity-agent

# 가상 환경 생성
uv venv

# 가상 환경 활성화
# macOS/Linux:
source .venv/bin/activate

# Windows:
.venv\Scripts\activate
```

### 3. 의존성 설치

**pyproject.toml 기반 설치 (권장):**
```bash
uv pip install -e .
```

**개발 도구 포함 설치:**
```bash
uv pip install -e ".[dev]"
```

이렇게 하면 Jupyter Notebook도 함께 설치됩니다.

### 4. API 키 설정

#### Anthropic Claude 사용 (권장)

1. [Anthropic Console](https://console.anthropic.com/)에서 API 키 발급
2. `.env.example`을 복사하여 `.env` 생성:
   ```bash
   cp .env.example .env
   ```
3. `.env` 파일 편집:
   ```bash
   ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
   ```

#### OpenAI 사용

1. [OpenAI Platform](https://platform.openai.com/)에서 API 키 발급
2. `.env` 파일 편집:
   ```bash
   OPENAI_API_KEY=sk-your-actual-key-here
   ```

### 5. 설치 확인

```bash
# Python 의존성 확인
python -c "import langgraph; import langchain; print('✅ 설치 완료!')"

# API 키 확인
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('✅ API 키 로드:', bool(os.getenv('ANTHROPIC_API_KEY') or os.getenv('OPENAI_API_KEY')))"
```

### 6. 첫 실행

```bash
# 예제 실행
python example_usage.py
```

## 프로젝트 구조 설명

```
code-coverity-agent/
│
├── coverity_agent.py          # 메인 에이전트 (여기에 모든 로직이 있음)
├── example_usage.py           # 단일 결함 수정 예제
├── batch_fix.py              # 배치 처리 스크립트
│
├── example_code/             # 예제 C++ 파일들
│   ├── main.cpp             # Uncaught Exception 예제
│   └── resource_leak.cpp    # Resource Leak 예제
│
├── pyproject.toml           # 프로젝트 설정 및 의존성
├── .env.example             # 환경 변수 템플릿
├── .env                     # 환경 변수 (gitignore됨)
├── README.md                # 프로젝트 문서
└── SETUP.md                 # 이 파일
```

## 트러블슈팅

### UV 설치 오류

**문제:** UV가 설치되지 않습니다.

**해결책:**
```bash
# pip로 대체 설치
pip install uv

# 또는 전통적인 방법 사용
pip install -r requirements.txt  # requirements.txt가 있다면
```

### ImportError: No module named 'langgraph'

**문제:** 의존성이 설치되지 않았습니다.

**해결책:**
```bash
# 가상 환경이 활성화되어 있는지 확인
which python  # Unix/Mac
where python  # Windows

# 의존성 재설치
uv pip install -e .
```

### API 키를 찾을 수 없음

**문제:** `ValueError: API 키가 설정되지 않았습니다`

**해결책:**
1. `.env` 파일이 프로젝트 루트에 있는지 확인
2. API 키가 올바르게 설정되었는지 확인
3. API 키 앞뒤에 공백이나 따옴표가 없는지 확인

예시:
```bash
# 올바름
ANTHROPIC_API_KEY=sk-ant-api03-xxxxx

# 틀림 (따옴표 있음)
ANTHROPIC_API_KEY="sk-ant-api03-xxxxx"

# 틀림 (공백 있음)
ANTHROPIC_API_KEY= sk-ant-api03-xxxxx
```

### 파일을 찾을 수 없음

**문제:** `FileNotFoundError`

**해결책:**
```bash
# 프로젝트 루트에서 실행하는지 확인
pwd  # 현재 디렉토리 확인

# 올바른 디렉토리로 이동
cd code-coverity-agent

# 스크립트 실행
python example_usage.py
```

### LangGraph 버전 충돌

**문제:** 버전 호환성 문제

**해결책:**
```bash
# 최신 버전으로 업데이트
uv pip install --upgrade langgraph langchain langchain-anthropic

# 또는 특정 버전 설치
uv pip install langgraph==0.2.62
```

## 고급 설정

### Jupyter Notebook 사용

개발 도구를 설치했다면 Jupyter를 사용할 수 있습니다:

```bash
# JupyterLab 실행
jupyter lab

# 또는 Jupyter Notebook
jupyter notebook
```

### 다른 LLM 모델 사용

`coverity_agent.py`의 `get_llm()` 함수를 수정:

```python
def get_llm(model_name: str = "claude-opus-4-20250514", temperature: float = 0):
    return ChatAnthropic(
        model=model_name,  # 원하는 모델로 변경
        temperature=temperature,
        max_tokens=8000
    )
```

사용 가능한 모델:
- `claude-sonnet-4-20250514` (기본, 빠르고 효율적)
- `claude-opus-4-20250514` (가장 강력, 느림)
- `claude-3-7-sonnet-latest` (이전 버전)

### 환경 변수 추가 설정

`.env` 파일에 추가 설정 가능:

```bash
# API 키
ANTHROPIC_API_KEY=your-key-here
OPENAI_API_KEY=your-key-here

# 로깅 레벨
LOG_LEVEL=INFO

# 기본 재시도 횟수
MAX_RETRIES=2
```

## 성능 팁

1. **Claude Sonnet 4.5 사용**: 속도와 품질의 균형이 좋습니다
2. **Claude Opus 4 사용**: 최고 품질이 필요한 경우
3. **배치 처리 활용**: 여러 결함을 한 번에 처리하면 효율적입니다
4. **컨텍스트 윈도우 조절**: 복잡한 코드는 컨텍스트를 늘립니다

## 다음 단계

설치가 완료되었다면:

1. **README.md 읽기**: 상세한 사용법 확인
2. **example_usage.py 실행**: 기본 예제 테스트
3. **batch_fix.py 실행**: 배치 처리 테스트
4. **커스터마이징**: 프로젝트 요구사항에 맞게 수정

## 지원

문제가 발생하면:
1. GitHub Issues에 문의
2. README.md의 트러블슈팅 섹션 확인
3. [LangGraph 문서](https://langchain-ai.github.io/langgraph/) 참조

## 라이선스

MIT License

---

**Happy Coding! 🚀**
