# Code Coverity Agent 🔧

LangGraph V1 기반 Coverity 정적 분석 결함 자동 수정 에이전트

[![LangGraph](https://img.shields.io/badge/LangGraph-v0.2+-blue.svg)](https://github.com/langchain-ai/langgraph)
[![Python](https://img.shields.io/badge/Python-3.9+-green.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 📖 소개

Code Coverity Agent는 **LangGraph V1**을 활용하여 Coverity 정적 분석 도구가 발견한 코드 결함을 자동으로 분석하고 수정하는 AI 에이전트입니다.

이 프로젝트는 [teddynote-lab/langgraph-v1-tutorial](https://github.com/teddynote-lab/langgraph-v1-tutorial)의 패턴과 구조를 기반으로 제작되었습니다.

### 주요 특징

- ✅ **자동 결함 분석**: AI를 사용한 심층 코드 분석
- ✅ **지능형 코드 수정**: LLM 기반 정확한 수정 코드 생성
- ✅ **자동 검증**: 수정 코드의 유효성 자동 검증
- ✅ **재시도 메커니즘**: 실패 시 자동 재시도
- ✅ **백업 자동 생성**: 원본 파일 안전 보관
- ✅ **배치 처리**: 여러 결함 동시 처리

### 작동 방식

```
START
  ↓
[파일 읽기] → [결함 분석] → [코드 수정] → [수정 검증]
                                               ↓
                                          ┌─ 성공 → [파일 저장] → END
                                          │
                                          └─ 실패 → 재시도 (최대 2회)
                                                ↓
                                              END
```

## 🚀 빠른 시작

### 1. 환경 설정

#### UV 설치

**macOS/Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows (PowerShell):**
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

#### 프로젝트 설정

```bash
# 저장소 클론
git clone <repository-url>
cd code-coverity-agent

# 가상 환경 생성 및 활성화
uv venv
source .venv/bin/activate  # macOS/Linux
# 또는
.venv\Scripts\activate  # Windows

# 의존성 설치
uv pip install -e .
```

### 2. API 키 설정

`.env` 파일을 생성하고 API 키를 설정합니다:

```bash
cp .env.example .env
```

`.env` 파일 내용:
```bash
# Anthropic API Key (권장)
ANTHROPIC_API_KEY=your-anthropic-api-key-here

# 또는 OpenAI API Key
OPENAI_API_KEY=your-openai-api-key-here
```

### 3. 실행

#### 단일 결함 수정

```bash
python example_usage.py
```

#### 배치 처리

```bash
python batch_fix.py
```

## 💻 사용법

### 기본 사용

```python
from coverity_agent import run_coverity_agent

result = run_coverity_agent(
    file_path="./example_code/main.cpp",
    line_number=46,
    cid="175326",
    description="CID 175326: Uncaught exception (UNCAUGHT_EXCEPT)",
    root_function="In function main() an exception of type std::length_error is thrown and never caught."
)

if result['status'] == 'success':
    print("✅ 결함 수정 성공!")
else:
    print(f"❌ 실패: {result['error_message']}")
```

### 고급 설정

```python
# 재시도 횟수 조정
result = run_coverity_agent(
    file_path="./src/main.cpp",
    line_number=100,
    cid="12345",
    description="...",
    root_function="...",
    max_retries=5  # 기본값: 2
)
```

### 배치 처리

```python
from batch_fix import run_batch_fixes

defects = [
    {
        "file_path": "./src/file1.cpp",
        "line_number": 100,
        "cid": "12345",
        "description": "...",
        "root_function": "..."
    },
    # ... 더 많은 결함
]

results = run_batch_fixes(defects)
print(f"성공: {results['success']}개, 실패: {results['failed']}개")
```

## 📂 프로젝트 구조

```
code-coverity-agent/
├── coverity_agent.py          # 메인 에이전트 구현
├── example_usage.py           # 단일 결함 수정 예제
├── batch_fix.py              # 배치 처리 스크립트
│
├── example_code/             # 예제 C++ 파일
│   ├── main.cpp             # Uncaught Exception 예제
│   └── resource_leak.cpp    # Resource Leak 예제
│
├── pyproject.toml           # 프로젝트 설정 및 의존성
├── .env.example             # 환경 변수 템플릿
└── README.md                # 이 문서
```

## 🔧 워크플로우 상세

### 1단계: 파일 읽기 (read_file_node)

- 소스 파일 전체를 읽습니다
- 문제 라인 주변 20줄의 컨텍스트를 추출합니다
- 라인 번호와 함께 보기 좋게 포맷팅합니다

### 2단계: 결함 분석 (analyze_issue_node)

LLM에게 다음 정보를 제공하여 분석합니다:
- Coverity ID와 설명
- 문제가 있는 코드 컨텍스트
- 루트 함수 정보

LLM은 다음을 응답합니다:
- 문제가 무엇인지
- 왜 문제가 되는지
- 어떻게 수정해야 하는지
- 고려해야 할 엣지 케이스

### 3단계: 코드 수정 (fix_code_node)

- 분석 결과를 바탕으로 전체 파일의 수정된 버전 생성
- 원본 포맷과 구조 유지
- 필요한 부분만 수정

### 4단계: 수정 검증 (validate_fix_node)

다음 기준으로 수정 코드를 검증합니다:
- 근본 원인이 해결되었는가?
- 모범 사례를 따르는가?
- 잠재적 부작용이 있는가?
- 문법적으로 올바른가?

검증 실패 시 자동으로 재시도합니다 (최대 2회).

### 5단계: 파일 저장 (save_fix_node)

- 원본 파일을 `.coverity_backup`으로 백업
- 수정된 코드를 원본 파일에 저장

## 📊 State 구조

```python
class CoverityAgentState(TypedDict):
    # 입력 정보
    file_path: str              # 소스 파일 경로
    line_number: int            # 결함 라인 번호
    cid: str                    # Coverity ID
    description: str            # 결함 설명
    root_function: str          # 루트 함수 정보
    
    # 처리 데이터
    original_code: str          # 원본 코드
    context_code: str           # 컨텍스트 코드
    analysis: str               # 분석 결과
    fixed_code: str             # 수정된 코드
    
    # 제어 플래그
    status: str                 # 현재 상태
    error_message: str          # 에러 메시지
    retry_count: int            # 재시도 횟수
    max_retries: int            # 최대 재시도 횟수
```

## 🎯 예제

### 예제 1: Uncaught Exception

**문제 코드:**
```cpp
int main() {
    DataProcessor processor;
    processor.addData("Item 1");
    
    // std::length_error가 발생하지만 catch되지 않음
    performDataProcessing(processor, 10);
    
    return 0;
}
```

**수정된 코드:**
```cpp
int main() {
    DataProcessor processor;
    processor.addData("Item 1");
    
    try {
        performDataProcessing(processor, 10);
    } catch (const std::length_error& e) {
        std::cerr << "Error: " << e.what() << std::endl;
        return 1;
    } catch (const std::exception& e) {
        std::cerr << "Unexpected error: " << e.what() << std::endl;
        return 1;
    }
    
    return 0;
}
```

### 예제 2: Resource Leak

**문제 코드:**
```cpp
bool processFile() {
    std::ifstream file(filename);
    
    if (!file.is_open()) {
        return false;
    }
    
    std::string line;
    while (std::getline(file, line)) {
        if (line.find("ERROR") != std::string::npos) {
            return false;  // 파일이 닫히지 않음!
        }
    }
    
    file.close();
    return true;
}
```

**수정된 코드:**
```cpp
bool processFile() {
    std::ifstream file(filename);
    
    if (!file.is_open()) {
        return false;
    }
    
    std::string line;
    bool hasError = false;
    
    while (std::getline(file, line)) {
        if (line.find("ERROR") != std::string::npos) {
            hasError = true;
            break;
        }
    }
    
    file.close();  // 항상 닫힘
    return !hasError;
}
```

## 🛠️ 커스터마이징

### LLM 모델 변경

`coverity_agent.py`의 `get_llm()` 함수에서 모델을 변경할 수 있습니다:

```python
def get_llm(model_name: str = "claude-opus-4-20250514", temperature: float = 0):
    # 더 강력한 모델 사용
    return ChatAnthropic(
        model=model_name,
        temperature=temperature,
        max_tokens=8000
    )
```

### 컨텍스트 윈도우 조정

`get_code_context()` 함수의 `context_lines` 파라미터를 조정:

```python
context_code, start_line, end_line = get_code_context(
    original_code, 
    state['line_number'],
    context_lines=30  # 기본값: 20
)
```

## ⚠️ 주의사항

1. **코드 검토**: AI가 생성한 코드는 반드시 검토 후 사용하세요
2. **테스트**: 수정된 코드는 충분한 테스트를 거쳐야 합니다
3. **백업**: 자동으로 생성되는 `.coverity_backup` 파일을 보관하세요
4. **API 비용**: LLM API 사용 비용이 발생할 수 있습니다

## 🔍 트러블슈팅

### API 키 오류
```
ValueError: API 키가 설정되지 않았습니다
```
→ `.env` 파일에 올바른 API 키를 설정하세요.

### 파일을 찾을 수 없음
```
FileNotFoundError: 파일을 읽을 수 없습니다
```
→ 파일 경로가 올바른지 확인하세요.

### 검증 실패
```
검증 실패 (최대 재시도 횟수 초과)
```
→ `max_retries`를 늘리거나 결함 설명을 더 구체적으로 제공하세요.

## 📚 참고 자료

- [LangGraph 공식 문서](https://langchain-ai.github.io/langgraph/)
- [teddynote-lab/langgraph-v1-tutorial](https://github.com/teddynote-lab/langgraph-v1-tutorial)
- [Anthropic Claude API](https://docs.anthropic.com/)
- [Coverity 문서](https://www.synopsys.com/software-integrity.html)

## 🤝 기여

버그 리포트, 기능 제안, Pull Request를 환영합니다!

## 📄 라이선스

MIT License

---

**Made with ❤️ using LangGraph V1**

기반 튜토리얼: [teddynote-lab/langgraph-v1-tutorial](https://github.com/teddynote-lab/langgraph-v1-tutorial)
