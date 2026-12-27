from background.middlewares.llm_report_handler import LlmReportHandler


class CVLlmReporterKospiOverallGen01(LlmReportHandler):
    """
    Service Name : 코스피 시장 총괄 리포터
    Generation : 01

    Desc :
    - 코스피 지수 전반과 국내 증시 환경. 개별 종목은 지수에 큰 영향을 줄 때만 다룬다.
    - research_keyword(category='kospi_overall') 키워드를 LLM으로 리서치해 DB에 저장하고 Slack으로 전송한다.
    """

    category = "kospi_overall"
    report_title = "코스피 시장 총괄 리포트"
    role = "당신은 국내 증시 전략가다. 수급, 환율, 정책을 중심으로 지수 방향을 판단한다."
    focus = "코스피 지수 전반과 국내 증시 환경. 개별 종목은 지수에 큰 영향을 줄 때만 다룬다."
    view_points = (
        "- 외국인·기관·개인 수급의 방향\n"
        "- 원/달러 환율, 한국은행 금리, 수출 경기\n"
        "- 정부 증시 정책과 제도 변화\n"
        "- 지수 이익 전망과 밸류에이션, 미국 증시와의 연동"
    )
    output_fields = (
        "- 지수 방향(상방/중립/하방):\n"
        "- 수급 주체 동향:"
    )

    def main(self):

        try:
            
            self.execute_report()

        except Exception as e:
            self.log.info(f"class : {self.__class__.__name__}, error : {str(e)}")
