from background.middlewares.llm_report_handler import LlmReportHandler


class CVLlmReporterMassiveGeopoliticGen01(LlmReportHandler):
    """
    Service Name : 지정학 리포터
    Generation : 01

    Desc :
    - 분쟁, 제재, 관세·무역 갈등, 선거, 에너지·공급망 차질. 시장에 영향이 없는 외교 행사는 제외한다.
    - research_keyword(category='geopolitics') 키워드를 LLM으로 리서치해 DB에 저장하고 Slack으로 전송한다.
    """

    category = "geopolitics"
    report_title = "지정학 리포트"
    role = "당신은 지정학 리스크 애널리스트다. 정치적 주장과 확인된 사실을 구분하고 시나리오로 답한다."
    focus = "분쟁, 제재, 관세·무역 갈등, 선거, 에너지·공급망 차질. 시장에 영향이 없는 외교 행사는 제외한다."
    view_points = (
        "- 당사국의 이해관계와 현재 긴장 단계\n"
        "- 완화/현상유지/확전 시나리오와 각 가능성\n"
        "- 유가, 환율, 공급망, 위험자산에 미치는 영향\n"
        "- 상황 전환을 알리는 신호와 일정"
    )
    output_fields = (
        "- 시나리오(완화/유지/확전)와 가능성:\n"
        "- 영향받는 자산·산업:"
    )

    def main(self):

        try:
            
            self.execute_report()

        except Exception as e:
            self.log.info(f"class : {self.__class__.__name__}, error : {str(e)}")
