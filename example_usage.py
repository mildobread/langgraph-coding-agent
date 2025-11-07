"""
Code Coverity Agent 사용 예제
============================

이 스크립트는 Code Coverity Agent의 기본적인 사용 방법을 보여줍니다.
"""

from coverity_agent import run_coverity_agent
from dotenv import load_dotenv

# 환경 변수 로드
load_dotenv()


def main():
    """간단한 사용 예제를 실행합니다."""
    
    print("\n" + "="*80)
    print("Code Coverity Agent 사용 예제")
    print("="*80 + "\n")
    
    # 예제 1: Uncaught Exception 수정
    print("📝 예제 1: Uncaught Exception 수정\n")
    
    result = run_coverity_agent(
        file_path="./example_code/main.cpp",
        line_number=46,  # performDataProcessing 호출 라인
        cid="175326",
        description="CID 175326: (#1 of 1): Uncaught exception (UNCAUGHT_EXCEPT)",
        root_function="In function main() an exception of type std::length_error is thrown and never caught."
    )
    
    # 결과 출력
    if result['status'] == 'success':
        print("\n✅ 수정 성공!")
        print(f"\n📄 분석 내용:")
        print("-" * 80)
        # 분석 내용의 일부만 출력
        analysis_preview = result['analysis'][:500]
        print(analysis_preview + "..." if len(result['analysis']) > 500 else analysis_preview)
        print("-" * 80)
        
        print(f"\n💾 파일 정보:")
        print(f"  - 원본 백업: {result['file_path']}.coverity_backup")
        print(f"  - 수정된 파일: {result['file_path']}")
        
        print("\n💡 팁: 수정된 코드를 검토한 후 테스트를 진행하세요!")
    else:
        print("\n❌ 수정 실패")
        print(f"오류: {result.get('error_message', '알 수 없는 오류')}")
    
    print("\n" + "="*80 + "\n")


if __name__ == "__main__":
    main()
