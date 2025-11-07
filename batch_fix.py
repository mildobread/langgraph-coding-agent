"""
배치 처리 스크립트
================

여러 개의 Coverity 결함을 한 번에 처리합니다.
"""

from coverity_agent import run_coverity_agent
from dotenv import load_dotenv
import json
from datetime import datetime
from pathlib import Path

# 환경 변수 로드
load_dotenv()


def run_batch_fixes(defects_list: list) -> dict:
    """
    여러 개의 결함을 배치로 처리합니다.
    
    Args:
        defects_list: 결함 정보 리스트
    
    Returns:
        처리 결과 요약
    """
    results = {
        "timestamp": datetime.now().isoformat(),
        "total": len(defects_list),
        "success": 0,
        "failed": 0,
        "details": []
    }
    
    print("\n" + "="*80)
    print(f"배치 처리 시작: 총 {len(defects_list)}개 결함")
    print("="*80 + "\n")
    
    for idx, defect in enumerate(defects_list, 1):
        print(f"\n{'='*80}")
        print(f"[{idx}/{len(defects_list)}] CID {defect['cid']} 처리 중...")
        print(f"{'='*80}")
        
        try:
            result = run_coverity_agent(**defect)
            
            if result['status'] == 'success':
                results['success'] += 1
                status_icon = "✅"
            else:
                results['failed'] += 1
                status_icon = "❌"
            
            results['details'].append({
                "cid": defect['cid'],
                "file": defect['file_path'],
                "line": defect['line_number'],
                "status": result['status'],
                "error": result.get('error_message', '')
            })
            
            print(f"\n{status_icon} CID {defect['cid']}: {result['status']}")
            
        except Exception as e:
            results['failed'] += 1
            results['details'].append({
                "cid": defect['cid'],
                "file": defect['file_path'],
                "line": defect['line_number'],
                "status": "exception",
                "error": str(e)
            })
            print(f"\n❌ CID {defect['cid']}: 예외 발생 - {str(e)}")
    
    # 결과 요약 출력
    print("\n\n" + "="*80)
    print("배치 처리 결과 요약")
    print("="*80)
    print(f"총 결함 수:       {results['total']}개")
    print(f"✅ 성공:         {results['success']}개")
    print(f"❌ 실패:         {results['failed']}개")
    print(f"성공률:          {results['success']/results['total']*100:.1f}%")
    print("="*80)
    
    # 상세 결과 출력
    print("\n상세 결과:")
    print("-" * 80)
    for detail in results['details']:
        status_icon = "✅" if detail['status'] == 'success' else "❌"
        print(f"{status_icon} CID {detail['cid']}: {detail['status']}")
        print(f"   파일: {detail['file']}:{detail['line']}")
        if detail['error']:
            print(f"   오류: {detail['error'][:100]}")
    print("="*80 + "\n")
    
    return results


def main():
    """배치 처리 예제를 실행합니다."""
    
    # 처리할 결함 목록
    defects = [
        {
            "file_path": "./example_code/main.cpp",
            "line_number": 46,
            "cid": "175326",
            "description": "CID 175326: (#1 of 1): Uncaught exception (UNCAUGHT_EXCEPT)",
            "root_function": "In function main() an exception of type std::length_error is thrown and never caught."
        },
        {
            "file_path": "./example_code/resource_leak.cpp",
            "line_number": 24,
            "cid": "175327",
            "description": "CID 175327: (#1 of 1): Resource leak (RESOURCE_LEAK)",
            "root_function": "In function FileProcessor::processFile() resource 'file' is not properly closed on error path."
        },
    ]
    
    # 배치 처리 실행
    results = run_batch_fixes(defects)
    
    # 결과를 JSON 파일로 저장
    output_file = f"batch_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"📄 결과가 저장되었습니다: {output_file}\n")
    
    return results


if __name__ == "__main__":
    main()
