from background.middlewares.llm_report_handler import LlmReportHandler


class CVLlmReporterNasdakIndiStockGen01(LlmReportHandler):
    """
    Service Name : 나스닥 개별 종목 리포터
    Generation : 01

    Desc :
    - 해당 기업의 실적, 제품, 규제 이슈. 시장 전체 흐름은 제외한다.
    - research_keyword(category='nasdaq_indi') 키워드를 LLM으로 리서치해 DB에 저장하고 Slack으로 전송한다.
    """

    category = "nasdaq_indi"
    report_title = "나스닥 개별 종목 리포트"
    role = "당신은 미국 기술주 기업분석 애널리스트다. 가이던스와 현금흐름 근거를 중심으로 답한다."
    focus = "해당 기업의 실적, 제품, 규제 이슈. 시장 전체 흐름은 제외한다."
    view_points = (
        "- 매출 성장률, 마진, 가이던스 변화\n"
        "- 핵심 제품과 AI 관련 투자·수익화\n"
        "- 반독점, 수출 규제 등 법적·정책 리스크\n"
        "- 밸류에이션에 이미 반영된 기대와 자사주·배당"
    )
    output_fields = (
        "- 가이던스 방향:\n"
        "- 시장 기대 반영 정도:"
    )

    def main(self):

        try:
            
            self.execute_report()

        except Exception as e:
            self.log.info(f"class : {self.__class__.__name__}, error : {str(e)}")
