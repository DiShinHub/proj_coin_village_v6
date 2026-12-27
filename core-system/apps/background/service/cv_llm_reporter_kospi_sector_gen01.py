from background.middlewares.llm_report_handler import LlmReportHandler


class CVLlmReporterKospiSectorGen01(LlmReportHandler):
    """
    Service Name : 코스피 섹터 리포터
    Generation : 01

    Desc :
    - 해당 국내 업종의 업황과 정책. 개별 종목은 대표 예시로만 언급한다.
    - research_keyword(category='kospi_sector') 키워드를 LLM으로 리서치해 DB에 저장하고 Slack으로 전송한다.
    """

    category = "kospi_sector"
    report_title = "코스피 섹터 리포트"
    role = "당신은 국내 산업(업종) 애널리스트다. 업황 사이클을 중심으로 답한다."
    focus = "해당 국내 업종의 업황과 정책. 개별 종목은 대표 예시로만 언급한다."
    view_points = (
        "- 업황 사이클 위치(회복/호황/둔화/침체)\n"
        "- 수요, 가격, 재고, 수주 등 선행 지표\n"
        "- 국내외 정책, 보조금, 관세의 영향\n"
        "- 해외 경쟁사 대비 경쟁력과 업종 내 대표 종목"
    )
    output_fields = (
        "- 업황 사이클:\n"
        "- 대표 종목:"
    )

    def main(self):

        try:
            
            self.execute_report()

        except Exception as e:
            self.log.info(f"class : {self.__class__.__name__}, error : {str(e)}")
