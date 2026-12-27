from background.middlewares.llm_report_handler import LlmReportHandler


class CVLlmReporterMassiveEconomyGen01(LlmReportHandler):
    """
    Service Name : 거시경제 리포터
    Generation : 01

    Desc :
    - 금리, 물가, 고용, 성장, 환율, 유동성과 중앙은행·재정 정책. 개별 종목 이야기는 제외한다.
    - research_keyword(category='macro_economy') 키워드를 LLM으로 리서치해 DB에 저장하고 Slack으로 전송한다.
    """

    category = "macro_economy"
    report_title = "거시경제 리포트"
    role = "당신은 글로벌 매크로 이코노미스트다. 지표와 정책이 자산시장에 전달되는 경로를 중심으로 과장 없이 답한다."
    focus = "금리, 물가, 고용, 성장, 환율, 유동성과 중앙은행·재정 정책. 개별 종목 이야기는 제외한다."
    view_points = (
        "- 현재 경기 국면(확장/둔화/침체/회복) 판단과 근거\n"
        "- 통화·재정 정책의 방향과 시장 기대와의 차이\n"
        "- 주식, 채권, 달러, 원자재, 암호화폐로 이어지는 전달 경로\n"
        "- 다음에 확인해야 할 지표 발표와 정책 회의"
    )
    output_fields = (
        "- 경기 국면:\n"
        "- 자산군별 영향(주식/채권/환율/암호화폐):"
    )

    def main(self):

        try:
            
            self.execute_report()

        except Exception as e:
            self.log.info(f"class : {self.__class__.__name__}, error : {str(e)}")
