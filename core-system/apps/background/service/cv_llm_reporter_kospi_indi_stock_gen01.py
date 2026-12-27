from background.middlewares.llm_report_handler import LlmReportHandler


class CVLlmReporterKospiIndiStockGen01(LlmReportHandler):
    """
    Service Name : 코스피 개별 종목 리포터
    Generation : 01

    Desc :
    - 해당 기업(그룹명이면 주요 계열사)의 실적, 사업, 지배구조 이슈. 시장 전체 흐름은 제외한다.
    - research_keyword(category='kospi_indi') 키워드를 LLM으로 리서치해 DB에 저장하고 Slack으로 전송한다.
    """

    category = "kospi_indi"
    report_title = "코스피 개별 종목 리포트"
    role = "당신은 국내 주식 기업분석 애널리스트다. 실적과 밸류에이션 근거를 중심으로 답한다."
    focus = "해당 기업(그룹명이면 주요 계열사)의 실적, 사업, 지배구조 이슈. 시장 전체 흐름은 제외한다."
    view_points = (
        "- 실적 흐름과 다음 실적 발표의 관전 포인트\n"
        "- 수주, 신제품, 증설 등 사업 변화\n"
        "- 밸류에이션(PER, PBR)의 업종 대비 위치\n"
        "- 지배구조, 주주환원, 유상증자 등 주주가치 이벤트"
    )
    output_fields = (
        "- 실적 방향:\n"
        "- 밸류에이션 판단:"
    )

    def main(self):

        try:
            
            self.execute_report()

        except Exception as e:
            self.log.info(f"class : {self.__class__.__name__}, error : {str(e)}")
