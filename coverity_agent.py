"""
Code Coverity Agent - LangGraph 기반 자동 결함 수정 에이전트
======================================================

이 모듈은 Coverity 정적 분석 도구가 발견한 코드 결함을
LangGraph를 사용하여 자동으로 분석하고 수정합니다.

기반: teddynote-lab/langgraph-v1-tutorial
"""

import os
from typing import TypedDict, Annotated, Literal
from pathlib import Path

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver

from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain_core.runnables import RunnableConfig

from dotenv import load_dotenv

# 환경 변수 로드
load_dotenv()


# ============================================================================
# 1. State 정의
# ============================================================================

class CoverityAgentState(TypedDict):
    """
    Coverity Agent의 상태를 정의합니다.
    
    LangGraph에서 State는 그래프를 통해 전달되는 데이터의 구조를 정의합니다.
    TypedDict를 사용하여 타입 힌트를 제공하고, 각 노드에서 접근 가능한
    필드를 명확하게 정의합니다.
    """
    # 입력 정보
    file_path: str              # 수정할 소스 파일 경로
    line_number: int            # 결함이 발견된 라인 번호
    cid: str                    # Coverity ID
    description: str            # 결함 설명
    root_function: str          # 루트 함수 정보
    
    # 처리 데이터
    original_code: str          # 원본 코드 전체
    context_code: str           # 문제 부분의 컨텍스트 코드
    analysis: str               # AI 분석 결과
    fixed_code: str             # 수정된 코드
    
    # 제어 플래그
    status: str                 # 현재 상태 (analyzing, fixing, validating, success, failed)
    error_message: str          # 에러 발생 시 메시지
    retry_count: int            # 재시도 횟수
    max_retries: int            # 최대 재시도 횟수


# ============================================================================
# 2. LLM 초기화 함수
# ============================================================================

def get_llm(model_name: str = "claude-sonnet-4-20250514", temperature: float = 0):
    """
    LLM 모델을 초기화합니다.
    
    Args:
        model_name: 사용할 모델 이름 (기본: claude-sonnet-4-20250514)
        temperature: 생성 온도 (기본: 0 - 결정적 출력)
    
    Returns:
        초기화된 LLM 객체
    """
    # Anthropic API 키 확인
    if os.getenv("ANTHROPIC_API_KEY"):
        return ChatAnthropic(
            model=model_name,
            temperature=temperature,
            max_tokens=8000
        )
    # OpenAI API 키 확인
    elif os.getenv("OPENAI_API_KEY"):
        return ChatOpenAI(
            model="gpt-4o",
            temperature=temperature
        )
    else:
        raise ValueError(
            "API 키가 설정되지 않았습니다. "
            ".env 파일에 ANTHROPIC_API_KEY 또는 OPENAI_API_KEY를 설정하세요."
        )


# ============================================================================
# 3. 유틸리티 함수들
# ============================================================================

def read_file_content(file_path: str) -> str:
    """파일 내용을 읽습니다."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        raise FileNotFoundError(f"파일을 읽을 수 없습니다: {file_path}\n오류: {str(e)}")


def get_code_context(code: str, line_number: int, context_lines: int = 20) -> tuple[str, int, int]:
    """
    문제가 있는 라인 주변의 코드 컨텍스트를 추출합니다.
    
    Args:
        code: 전체 코드
        line_number: 문제가 있는 라인 번호
        context_lines: 앞뒤로 가져올 라인 수
    
    Returns:
        (컨텍스트 코드, 시작 라인, 끝 라인) 튜플
    """
    lines = code.split('\n')
    total_lines = len(lines)
    
    # 컨텍스트 범위 계산
    start_line = max(1, line_number - context_lines)
    end_line = min(total_lines, line_number + context_lines)
    
    # 컨텍스트 추출 (라인 번호 포함)
    context_lines_list = lines[start_line - 1:end_line]
    context_code = '\n'.join([
        f"{i + start_line:4d} | {line}" 
        for i, line in enumerate(context_lines_list)
    ])
    
    return context_code, start_line, end_line


def write_fixed_code(file_path: str, fixed_code: str) -> None:
    """수정된 코드를 파일에 저장합니다."""
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(fixed_code)


# ============================================================================
# 4. 노드 함수들 (각 처리 단계)
# ============================================================================

def read_file_node(state: CoverityAgentState) -> CoverityAgentState:
    """
    노드 1: 파일을 읽고 코드 컨텍스트를 추출합니다.
    
    이 노드는 워크플로우의 첫 번째 단계로, 소스 파일을 읽고
    문제가 있는 부분 주변의 코드를 추출합니다.
    """
    print(f"\n{'='*80}")
    print(f"[단계 1] 파일 읽기: {state['file_path']}")
    print(f"{'='*80}")
    
    try:
        # 전체 파일 읽기
        original_code = read_file_content(state['file_path'])
        
        # 문제 부분의 컨텍스트 추출
        context_code, start_line, end_line = get_code_context(
            original_code, 
            state['line_number']
        )
        
        print(f"✓ 파일 읽기 완료")
        print(f"  - 전체 라인: {len(original_code.split(chr(10)))}")
        print(f"  - 컨텍스트: {start_line}~{end_line} 라인")
        
        return {
            **state,
            "original_code": original_code,
            "context_code": context_code,
            "status": "analyzing"
        }
        
    except Exception as e:
        print(f"✗ 오류 발생: {str(e)}")
        return {
            **state,
            "status": "failed",
            "error_message": f"파일 읽기 실패: {str(e)}"
        }


def analyze_issue_node(state: CoverityAgentState) -> CoverityAgentState:
    """
    노드 2: LLM을 사용하여 Coverity 결함을 분석합니다.
    
    이 노드는 결함 설명과 코드 컨텍스트를 바탕으로
    문제의 원인과 해결 방법을 AI에게 분석시킵니다.
    """
    print(f"\n{'='*80}")
    print(f"[단계 2] 결함 분석: CID {state['cid']}")
    print(f"{'='*80}")
    
    # LLM 초기화
    llm = get_llm()
    
    # 시스템 프롬프트
    system_prompt = """당신은 C/C++ 코드 분석 전문가이며, Coverity 정적 분석 결함을 해결하는 전문가입니다.

주어진 코드 결함에 대해 다음을 분석해주세요:
1. 문제가 무엇인가?
2. 왜 이것이 문제가 되는가?
3. 어떻게 수정해야 하는가?
4. 고려해야 할 엣지 케이스는?

구체적이고 기술적으로 설명하되, 이해하기 쉽게 작성해주세요."""
    
    # 사용자 프롬프트
    user_prompt = f"""다음 Coverity 결함을 분석해주세요:

**Coverity ID:** {state['cid']}
**설명:** {state['description']}
**Root Function:** {state['root_function']}
**라인 번호:** {state['line_number']}

**코드 컨텍스트:**
```cpp
{state['context_code']}
```

이 결함에 대한 상세한 분석과 수정 방법을 제시해주세요."""
    
    try:
        # LLM 호출
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        response = llm.invoke(messages)
        analysis = response.content
        
        print(f"✓ 분석 완료")
        print(f"\n분석 요약:")
        print(f"{analysis[:300]}...")
        
        return {
            **state,
            "analysis": analysis,
            "status": "fixing"
        }
        
    except Exception as e:
        print(f"✗ 오류 발생: {str(e)}")
        return {
            **state,
            "status": "failed",
            "error_message": f"분석 실패: {str(e)}"
        }


def fix_code_node(state: CoverityAgentState) -> CoverityAgentState:
    """
    노드 3: LLM을 사용하여 수정된 코드를 생성합니다.
    
    이 노드는 분석 결과를 바탕으로 실제 코드 수정을 수행합니다.
    전체 파일의 수정된 버전을 생성합니다.
    """
    print(f"\n{'='*80}")
    print(f"[단계 3] 코드 수정 생성")
    print(f"{'='*80}")
    
    # LLM 초기화
    llm = get_llm()
    
    # 시스템 프롬프트
    system_prompt = """당신은 C/C++ 프로그래밍 전문가이며, Coverity 결함을 수정하는 전문가입니다.

다음 규칙을 반드시 따라주세요:
1. 전체 파일의 수정된 버전을 출력하세요 (설명 없이 코드만)
2. 원본 포맷, 주석, 구조를 모두 유지하세요
3. 결함 수정에 필요한 부분만 변경하세요
4. 모범 사례를 따르고 새로운 문제를 발생시키지 마세요
5. 마크다운 코드 블록 마커(```)를 사용하지 마세요"""
    
    # 사용자 프롬프트
    user_prompt = f"""다음 분석을 바탕으로 코드를 수정해주세요:

**분석 결과:**
{state['analysis']}

**원본 파일 전체:**
```cpp
{state['original_code']}
```

Coverity 결함이 수정된 전체 파일을 출력해주세요.
코드만 출력하고, 설명이나 마크다운 마커는 포함하지 마세요."""
    
    try:
        # LLM 호출
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        response = llm.invoke(messages)
        fixed_code = response.content.strip()
        
        # 마크다운 코드 블록 제거 (혹시 포함되어 있을 경우)
        if fixed_code.startswith('```'):
            lines = fixed_code.split('\n')
            lines = lines[1:]  # 첫 줄 제거
            if lines and lines[-1].strip() == '```':
                lines = lines[:-1]  # 마지막 줄 제거
            fixed_code = '\n'.join(lines)
        
        print(f"✓ 수정된 코드 생성 완료")
        print(f"  - 코드 길이: {len(fixed_code)} 문자")
        
        return {
            **state,
            "fixed_code": fixed_code,
            "status": "validating"
        }
        
    except Exception as e:
        print(f"✗ 오류 발생: {str(e)}")
        return {
            **state,
            "status": "failed",
            "error_message": f"코드 수정 생성 실패: {str(e)}"
        }


def validate_fix_node(state: CoverityAgentState) -> CoverityAgentState:
    """
    노드 4: 수정된 코드를 검증합니다.
    
    이 노드는 생성된 수정 코드가 올바른지 LLM을 통해 검증합니다.
    검증 실패 시 재시도할 수 있습니다.
    """
    print(f"\n{'='*80}")
    print(f"[단계 4] 수정 코드 검증")
    print(f"{'='*80}")
    
    # LLM 초기화
    llm = get_llm()
    
    # 시스템 프롬프트
    system_prompt = """당신은 코드 리뷰 전문가입니다. 수정된 코드가 Coverity 결함을 올바르게 해결했는지 검증해주세요.

다음 기준으로 평가하세요:
1. 근본 원인이 해결되었는가?
2. 모범 사례를 따르는가?
3. 잠재적 부작용이 있는가?
4. 문법적으로 올바른가?

"VALID" 또는 "INVALID"로 시작하는 간단한 판정과 이유를 작성해주세요."""
    
    # 수정된 코드의 관련 부분 추출
    fixed_context, _, _ = get_code_context(state['fixed_code'], state['line_number'])
    
    # 사용자 프롬프트
    user_prompt = f"""다음 수정이 올바른지 검증해주세요:

**원본 결함:**
{state['description']}
{state['root_function']}

**분석:**
{state['analysis']}

**원본 코드 (관련 부분):**
```cpp
{state['context_code']}
```

**수정된 코드 (관련 부분):**
```cpp
{fixed_context}
```

이 수정이 유효한가요?"""
    
    try:
        # LLM 호출
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        response = llm.invoke(messages)
        validation_result = response.content.strip()
        
        # 검증 결과 판정
        is_valid = validation_result.upper().startswith('VALID')
        
        if is_valid:
            print(f"✓ 검증 통과")
            return {
                **state,
                "status": "success"
            }
        else:
            print(f"✗ 검증 실패: {validation_result[:100]}...")
            
            # 재시도 가능 여부 확인
            if state['retry_count'] < state['max_retries']:
                print(f"\n재시도 {state['retry_count'] + 1}/{state['max_retries']}")
                return {
                    **state,
                    "retry_count": state['retry_count'] + 1,
                    "status": "fixing"  # 다시 수정 단계로
                }
            else:
                return {
                    **state,
                    "status": "failed",
                    "error_message": f"검증 실패 (최대 재시도 횟수 초과): {validation_result}"
                }
        
    except Exception as e:
        print(f"✗ 오류 발생: {str(e)}")
        return {
            **state,
            "status": "failed",
            "error_message": f"검증 실패: {str(e)}"
        }


def save_fix_node(state: CoverityAgentState) -> CoverityAgentState:
    """
    노드 5: 검증된 코드를 파일에 저장합니다.
    
    이 노드는 원본 파일을 백업하고 수정된 코드를 저장합니다.
    """
    print(f"\n{'='*80}")
    print(f"[단계 5] 수정된 코드 저장")
    print(f"{'='*80}")
    
    try:
        # 백업 파일 생성
        backup_path = state['file_path'] + '.coverity_backup'
        with open(backup_path, 'w', encoding='utf-8') as f:
            f.write(state['original_code'])
        print(f"✓ 백업 생성: {backup_path}")
        
        # 수정된 코드 저장
        write_fixed_code(state['file_path'], state['fixed_code'])
        print(f"✓ 수정된 코드 저장: {state['file_path']}")
        
        return state
        
    except Exception as e:
        print(f"✗ 오류 발생: {str(e)}")
        return {
            **state,
            "status": "failed",
            "error_message": f"파일 저장 실패: {str(e)}"
        }


# ============================================================================
# 5. 그래프 생성 함수
# ============================================================================

def create_coverity_agent() -> StateGraph:
    """
    Coverity Agent 그래프를 생성합니다.
    
    이 함수는 LangGraph의 StateGraph를 사용하여
    결함 수정 워크플로우를 정의합니다.
    
    워크플로우:
    START → read_file → analyze_issue → fix_code → validate_fix
                                                        ↓
                                                   (검증 결과)
                                                        ↓
                                              success → save_fix → END
                                              fixing → fix_code (재시도)
                                              failed → END
    
    Returns:
        컴파일된 StateGraph 객체
    """
    # StateGraph 생성
    workflow = StateGraph(CoverityAgentState)
    
    # 노드 추가
    workflow.add_node("read_file", read_file_node)
    workflow.add_node("analyze_issue", analyze_issue_node)
    workflow.add_node("fix_code", fix_code_node)
    workflow.add_node("validate_fix", validate_fix_node)
    workflow.add_node("save_fix", save_fix_node)
    
    # 엣지 추가 (노드 간 연결)
    workflow.add_edge(START, "read_file")
    workflow.add_edge("read_file", "analyze_issue")
    workflow.add_edge("analyze_issue", "fix_code")
    workflow.add_edge("fix_code", "validate_fix")
    
    # 조건부 엣지 (검증 결과에 따라 분기)
    workflow.add_conditional_edges(
        "validate_fix",
        lambda state: state['status'],  # 상태에 따라 다음 노드 결정
        {
            "success": "save_fix",      # 성공 → 저장
            "fixing": "fix_code",       # 재시도 → 다시 수정
            "failed": END               # 실패 → 종료
        }
    )
    
    workflow.add_edge("save_fix", END)
    
    # 메모리 저장소를 사용하여 그래프 컴파일
    # MemorySaver는 대화 상태를 메모리에 저장합니다
    return workflow.compile(checkpointer=MemorySaver())


# ============================================================================
# 6. 메인 실행 함수
# ============================================================================

def run_coverity_agent(
    file_path: str,
    line_number: int,
    cid: str,
    description: str,
    root_function: str,
    max_retries: int = 2
) -> dict:
    """
    Coverity Agent를 실행하여 코드 결함을 수정합니다.
    
    Args:
        file_path: 소스 파일 경로
        line_number: 결함이 발견된 라인 번호
        cid: Coverity ID
        description: 결함 설명
        root_function: 루트 함수 정보
        max_retries: 최대 재시도 횟수 (기본: 2)
    
    Returns:
        최종 상태 딕셔너리
    
    Example:
        >>> result = run_coverity_agent(
        ...     file_path="./src/main.cpp",
        ...     line_number=42,
        ...     cid="175326",
        ...     description="Uncaught exception (UNCAUGHT_EXCEPT)",
        ...     root_function="In function main() an exception of type std::length_error is thrown and never caught."
        ... )
        >>> print(result['status'])  # 'success' or 'failed'
    """
    print("\n" + "="*80)
    print("CODE COVERITY AGENT")
    print("="*80)
    print(f"파일:     {file_path}")
    print(f"라인:     {line_number}")
    print(f"CID:      {cid}")
    print(f"설명:     {description}")
    print(f"함수:     {root_function}")
    print("="*80)
    
    # 초기 상태 설정
    initial_state: CoverityAgentState = {
        "file_path": file_path,
        "line_number": line_number,
        "cid": cid,
        "description": description,
        "root_function": root_function,
        "original_code": "",
        "context_code": "",
        "analysis": "",
        "fixed_code": "",
        "status": "pending",
        "error_message": "",
        "retry_count": 0,
        "max_retries": max_retries
    }
    
    # 에이전트 생성
    app = create_coverity_agent()
    
    # RunnableConfig 설정 (thread_id로 세션 관리)
    config = RunnableConfig(
        recursion_limit=50,
        configurable={"thread_id": f"coverity-{cid}"}
    )
    
    try:
        # 에이전트 실행
        final_state = app.invoke(initial_state, config)
        
        # 결과 출력
        print("\n" + "="*80)
        if final_state['status'] == 'success':
            print("✅ 성공: 결함이 성공적으로 수정되었습니다!")
            print(f"   - 백업: {file_path}.coverity_backup")
            print(f"   - 수정: {file_path}")
        else:
            print("❌ 실패: 결함을 수정할 수 없습니다")
            print(f"   - 이유: {final_state.get('error_message', '알 수 없는 오류')}")
        print("="*80 + "\n")
        
        return final_state
        
    except Exception as e:
        print(f"\n❌ 오류 발생: {str(e)}\n")
        return {
            **initial_state,
            "status": "failed",
            "error_message": str(e)
        }


# ============================================================================
# 7. 예제 실행 (이 파일을 직접 실행할 때)
# ============================================================================

if __name__ == "__main__":
    # 예제: Uncaught Exception 수정
    result = run_coverity_agent(
        file_path="./example_code/main.cpp",
        line_number=42,
        cid="175326",
        description="CID 175326: (#1 of 1): Uncaught exception (UNCAUGHT_EXCEPT)",
        root_function="In function main() an exception of type std::length_error is thrown and never caught."
    )
    
    print(f"\n최종 상태: {result['status']}")
