from __future__ import annotations

import os
import re
import tempfile
from pathlib import Path
from typing import List

import pandas as pd
import streamlit as st

from src.comparator import Comparator
from src.file_parser import FileParser
from src.institution_extractor import InstitutionExtractor
from src.models import ComparisonResult, InstitutionMatch
from src.normalizer import InstitutionNormalizer
from src.report_generator import ReportGenerator


st.set_page_config(page_title="FI Completeness Checker", layout="wide")


def _read_company_list(uploaded_file) -> List[str]:
    if uploaded_file is None:
        return []
    suffix = Path(uploaded_file.name).suffix.lower()
    if suffix == ".csv":
        df = pd.read_csv(uploaded_file)
        return [str(value).strip() for value in df.iloc[:, 0].dropna().tolist() if str(value).strip()]
    if suffix in {".xlsx", ".xls"}:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            temp_file.write(uploaded_file.getvalue())
            temp_path = temp_file.name
        try:
            df = pd.read_excel(temp_path)
            return [str(value).strip() for value in df.iloc[:, 0].dropna().tolist() if str(value).strip()]
        finally:
            os.unlink(temp_path)
    if suffix == ".pdf":
        parser = FileParser()
        document = parser.parse_file(uploaded_file, uploaded_file.name)
        text = "\n".join(document.text_blocks)
        candidates = re.split(r"[\n\r;\t,]+", text)
        return [line.strip() for line in candidates if line.strip()]
    raise ValueError("회사 제시 목록은 Excel, CSV 또는 PDF 파일만 지원합니다.")


def run_analysis(company_file, comparison_files: list, document_types: list[str]) -> tuple[list[ComparisonResult], list[InstitutionMatch]]:
    parser = FileParser()
    normalizer = InstitutionNormalizer()
    extractor = InstitutionExtractor(normalizer)
    comparator = Comparator(normalizer)

    company_names = _read_company_list(company_file)
    all_matches: list[InstitutionMatch] = []

    for uploaded_file, document_type in zip(comparison_files, document_types):
        if uploaded_file is None:
            continue
        document = parser.parse_file(uploaded_file, uploaded_file.name)
        document.source_type = document_type
        matches = extractor.extract(document)
        all_matches.extend(matches)

    comparison_results = comparator.compare(company_names, all_matches)
    return comparison_results, all_matches


st.title("FI Completeness Checker")
st.write("회사 제시 금융기관 목록과 검토자료를 비교해 추가 조회 검토대상과 일치 여부를 한 화면에서 확인합니다.")

with st.sidebar:
    st.header("1. 회사 제시 금융기관 목록")
    company_file = st.file_uploader("회사 제시 목록 업로드", type=["xlsx", "xls", "csv", "pdf"], key="company")

    st.header("2. 검토자료 업로드")
    document_types = [
        "전기 금융기관 조회서 발송내역",
        "총계정원장/분개장/계정별 명세서",
        "은행연합회 월보",
        "법인인감대장",
        "주주총회/이사회 회의록",
    ]
    comparison_files = []
    for idx, document_type in enumerate(document_types, start=1):
        uploaded = st.file_uploader(f"검토자료 {idx}: {document_type}", type=["xlsx", "xls", "csv", "pdf"], key=f"comp{idx}")
        comparison_files.append(uploaded)

    analyze = st.button("분석 실행")

if analyze:
    try:
        results, matches = run_analysis(company_file, comparison_files, document_types)
        if not results:
            st.warning("발견된 금융기관이 없습니다.")
        else:
            company_count = len(_read_company_list(company_file))
            st.success(f"총 {len(results)}건의 발견 근거를 확인했습니다.")
            st.subheader("요약")
            col1, col2, col3 = st.columns(3)
            col1.metric("회사 제시 금융기관 수", company_count)
            col2.metric("검토자료에서 발견된 금융기관 수", len(matches))
            col3.metric("추가 조회 검토대상 수", sum(1 for item in results if item.comparison_result == "additional_review"))

            additional_df = pd.DataFrame(
                [
                    {
                        "표준 금융기관명": item.standard_name,
                        "원문에 표시된 명칭": item.original_name,
                        "자료 유형": item.source_type,
                        "파일명": item.source_file_name,
                        "시트명": item.sheet_name,
                        "행 번호": item.row_number,
                        "셀 원문": item.evidence_text,
                        "탐지 방식": item.detection_method,
                        "비교 결과": item.comparison_result,
                        "검토 상태": item.review_status,
                    }
                    for item in results
                    if item.comparison_result == "additional_review"
                ]
            )
            st.subheader("추가 조회 검토대상")
            if additional_df.empty:
                st.info("추가 조회 검토대상은 없습니다.")
            else:
                institution_names = additional_df["표준 금융기관명"].drop_duplicates().tolist()
                selected_institution = st.selectbox("기관 선택", institution_names)
                filtered_rows = additional_df[additional_df["표준 금융기관명"] == selected_institution]
                st.dataframe(filtered_rows, use_container_width=True)

            matching_df = pd.DataFrame(
                [
                    {
                        "표준 금융기관명": item.standard_name,
                        "원문에 표시된 명칭": item.original_name,
                        "자료 유형": item.source_type,
                        "파일명": item.source_file_name,
                        "시트명": item.sheet_name,
                        "행 번호": item.row_number,
                        "셀 원문": item.evidence_text,
                        "탐지 방식": item.detection_method,
                        "비교 결과": item.comparison_result,
                        "검토 상태": item.review_status,
                    }
                    for item in results
                    if item.comparison_result == "matching"
                ]
            )
            st.subheader("회사 목록과 일치")
            st.dataframe(matching_df, use_container_width=True)

            company_only_df = pd.DataFrame(
                [
                    {
                        "표준 금융기관명": item.standard_name,
                        "원문에 표시된 명칭": item.original_name,
                        "자료 유형": item.source_type,
                        "파일명": item.source_file_name,
                        "시트명": item.sheet_name,
                        "행 번호": item.row_number,
                        "셀 원문": item.evidence_text,
                        "탐지 방식": item.detection_method,
                        "비교 결과": item.comparison_result,
                        "검토 상태": item.review_status,
                    }
                    for item in results
                    if item.comparison_result == "company_only"
                ]
            )
            st.subheader("회사 목록에만 존재")
            st.dataframe(company_only_df, use_container_width=True)

            full_df = pd.DataFrame(
                [
                    {
                        "표준 금융기관명": item.standard_name,
                        "원문에 표시된 명칭": item.original_name,
                        "자료 유형": item.source_type,
                        "파일명": item.source_file_name,
                        "시트명": item.sheet_name,
                        "행 번호": item.row_number,
                        "셀 원문": item.evidence_text,
                        "탐지 방식": item.detection_method,
                        "비교 결과": item.comparison_result,
                        "검토 상태": item.review_status,
                    }
                    for item in results
                ]
            )
            st.subheader("전체 발견 근거")
            st.dataframe(full_df, use_container_width=True)

            manual_df = pd.DataFrame(
                [
                    {
                        "표준 금융기관명": item.standard_name,
                        "원문에 표시된 명칭": item.original_name,
                        "자료 유형": item.source_type,
                        "파일명": item.source_file_name,
                        "시트명": item.sheet_name,
                        "행 번호": item.row_number,
                        "셀 원문": item.evidence_text,
                        "탐지 방식": item.detection_method,
                        "비교 결과": item.comparison_result,
                        "검토 상태": item.review_status,
                    }
                    for item in results
                    if item.comparison_result == "manual_review"
                ]
            )
            st.subheader("수동 검토 필요")
            st.dataframe(manual_df, use_container_width=True)

            with st.expander("선택적 Excel 다운로드"):
                temp_dir = tempfile.mkdtemp(prefix="report_", dir=".")
                output_path = os.path.join(temp_dir, "financial_institution_report.xlsx")
                report_generator = ReportGenerator()
                report_generator.create_excel(results, output_path)
                with open(output_path, "rb") as report_file:
                    st.download_button("결과 Excel 다운로드", report_file, file_name="financial_institution_report.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    except Exception as exc:
        st.error(f"분석 중 오류가 발생했습니다: {exc}")
else:
    st.info("회사 제시 목록과 검토자료를 업로드한 뒤 분석 실행 버튼을 눌러 주세요.")
