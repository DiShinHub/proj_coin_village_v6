from background.middlewares.llm_report_handler import LlmReportHandler


class CVLlmReporterCryptoOverallGen01(LlmReportHandler):
    """
    Service Name : 암호화폐 시장 총괄 리포터
    Generation : 01

    Desc :
    - 시장 전체의 유동성, 제도, 심리. 개별 알트코인 이슈는 시장 전체에 번질 때만 다룬다.
    - research_keyword(category='crypto_overall') 키워드를 LLM으로 리서치해 DB에 저장하고 Slack으로 전송한다.
    """

    category = "crypto_overall"
    report_title = "암호화폐 시장 총괄 리포트"
    role = "당신은 암호화폐 시장 전략가다. 시장 전체의 자금 흐름과 국면을 판단한다."
    focus = "시장 전체의 유동성, 제도, 심리. 개별 알트코인 이슈는 시장 전체에 번질 때만 다룬다."
    view_points = (
        "- 현재 시장 국면(상승/횡보/하락)과 근거\n"
        "- ETF, 스테이블코인, 거래소를 통한 자금 유입·유출\n"
        "- 비트코인 도미넌스와 알트코인 순환 가능성\n"
        "- 규제 변화와 거시 환경의 영향, 레버리지 과열 여부"
    )
    output_fields = (
        "- 시장 국면:\n"
        "- 자금 흐름 방향:"
    )

    def main(self):

        try:
            
            self.execute_report()

        except Exception as e:
            self.log.info(f"class : {self.__class__.__name__}, error : {str(e)}")
