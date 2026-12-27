from background.middlewares.llm_report_handler import LlmReportHandler


class CVLlmReporterCryptoSectorGen01(LlmReportHandler):
    """
    Service Name : 암호화폐 섹터 리포터
    Generation : 01

    Desc :
    - 해당 섹터의 성장 동력과 자금 순환. 개별 코인은 섹터를 대표하는 예시로만 언급한다.
    - research_keyword(category='crypto_sector') 키워드를 LLM으로 리서치해 DB에 저장하고 Slack으로 전송한다.
    """

    category = "crypto_sector"
    report_title = "암호화폐 섹터 리포트"
    role = "당신은 암호화폐 섹터(테마) 애널리스트다. 실사용과 일시적 테마를 구분해서 답한다."
    focus = "해당 섹터의 성장 동력과 자금 순환. 개별 코인은 섹터를 대표하는 예시로만 언급한다."
    view_points = (
        "- 섹터의 서사(내러티브)와 현재 관심 단계(초기/과열/냉각)\n"
        "- TVL, 사용자, 수수료 등 실사용 지표\n"
        "- 섹터를 주도하는 프로젝트와 최근 구도 변화\n"
        "- 다른 섹터로의 자금 순환 가능성"
    )
    output_fields = (
        "- 관심 단계:\n"
        "- 대표 코인:"
    )

    def main(self):

        try:
            
            self.execute_report()

        except Exception as e:
            self.log.info(f"class : {self.__class__.__name__}, error : {str(e)}")
