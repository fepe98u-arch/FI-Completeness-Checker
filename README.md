# FI Completeness Checker

이 프로젝트는 감사인 검토 과정에서 회사가 제출한 금융기관 목록과 비교자료를 비교해,
추가 조회 검토대상과 일치 항목을 한 화면에서 확인하는 Streamlit 웹 애플리케이션입니다.

## 현재 구현 내용

- 회사 제시 금융기관 목록 업로드
- 검토자료 Excel/CSV 업로드
- 금융기관 별칭 사전 기반 정규화
- 회사 제시 목록과 검토자료 발견 결과 비교
- 4분류 결과 표시
  - 추가 조회 검토대상
  - 회사 목록과 일치
  - 회사 목록에만 존재
  - 수동 검토 필요
- 발견 근거(파일명, 시트명, 행 번호, 셀 원문) 보존
- 선택적 Excel 다운로드

## 실행 방법

1. 의존성 설치
   - C:/Users/user/AppData/Local/Python/pythoncore-3.14-64/python.exe -m pip install -r requirements.txt
2. 앱 실행
   - C:/Users/user/AppData/Local/Python/pythoncore-3.14-64/python.exe -m streamlit run app.py

## 테스트 방법

- C:/Users/user/AppData/Local/Python/pythoncore-3.14-64/Scripts/pytest.exe -q

## 현재 지원 형식

- Excel(.xlsx, .xls)
- CSV(.csv)

## 미지원 기능

- PDF 입력
- Word 입력
- OCR
- 외부 API / LLM 연동
