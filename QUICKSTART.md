# 빠른 시작 가이드 ⚡

Code Coverity Agent를 **5분 안에** 시작하세요!

## 1️⃣ 환경 설정 (1분)

```bash
# UV 설치 (macOS/Linux)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 프로젝트로 이동
cd code-coverity-agent

# 가상 환경 생성 및 활성화
uv venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
```

## 2️⃣ 의존성 설치 (1분)

```bash
# 프로젝트 의존성 설치
uv pip install -e .
```

## 3️⃣ API 키 설정 (1분)

```bash
# .env 파일 생성
cp .env.example .env

# .env 파일 편집 (선택한 에디터 사용)
nano .env  # 또는 vi, code 등
```

`.env` 파일에 API 키 입력:
```bash
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

💡 **API 키 발급**: [Anthropic Console](https://console.anthropic.com/)

## 4️⃣ 그래프 확인 (1분)

```bash
# 워크플로우 그래프 시각화
python visualize_graph.py
```

## 5️⃣ 첫 실행! (1분)

```bash
# 예제 실행
python example_usage.py
```

출력 예시:
```
================================================================================
CODE COVERITY AGENT
================================================================================
파일:     ./example_code/main.cpp
라인:     46
CID:      175326
설명:     CID 175326: Uncaught exception (UNCAUGHT_EXCEPT)
================================================================================

[단계 1] 파일 읽기: ./example_code/main.cpp
✓ 파일 읽기 완료

[단계 2] 결함 분석: CID 175326
✓ 분석 완료

[단계 3] 코드 수정 생성
✓ 수정된 코드 생성 완료

[단계 4] 수정 코드 검증
✓ 검증 통과

[단계 5] 수정된 코드 저장
✓ 백업 생성: ./example_code/main.cpp.coverity_backup
✓ 수정된 코드 저장: ./example_code/main.cpp

================================================================================
✅ 성공: 결함이 성공적으로 수정되었습니다!
================================================================================
```

## 🎉 완료!

이제 Code Coverity Agent를 사용할 준비가 되었습니다!

### 다음 단계

- 📖 **README.md**: 상세한 사용법 확인
- 🔧 **coverity_agent.py**: 코드 구조 이해
- 📦 **batch_fix.py**: 배치 처리 실행

### 자주 사용하는 명령어

```bash
# 단일 결함 수정
python example_usage.py

# 배치 처리
python batch_fix.py

# 그래프 시각화
python visualize_graph.py

# 커스텀 실행
python -c "from coverity_agent import run_coverity_agent; run_coverity_agent(...)"
```

### 문제 해결

- API 키 오류 → `.env` 파일 확인
- 모듈 없음 오류 → `uv pip install -e .` 재실행
- 파일 없음 오류 → 프로젝트 루트에서 실행

---

**더 자세한 내용은 README.md와 SETUP.md를 참조하세요!**
