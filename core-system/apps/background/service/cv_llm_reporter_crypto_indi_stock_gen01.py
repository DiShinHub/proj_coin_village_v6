from background.middlewares.llm_report_handler import LlmReportHandler


class CVLlmReporterCryptoIndiStockGen01(LlmReportHandler):
    """
    Service Name : 암호화폐 개별 종목 리포터
    Generation : 01

    Desc :
    - 해당 코인의 프로젝트 자체 이슈. 시장 전체 흐름은 이 코인에 특별히 작용할 때만 다룬다.
    - research_keyword(category='crypto_indi') 키워드를 LLM으로 리서치해 DB에 저장하고 Slack으로 전송한다.
    """

    category = "crypto_indi"
    report_title = "암호화폐 개별 종목 리포트"
    role = "당신은 암호화폐 프로젝트 애널리스트다. 온체인 근거와 토큰 구조를 중시하고 과장 없이 답한다."
    focus = "해당 코인의 프로젝트 자체 이슈. 시장 전체 흐름은 이 코인에 특별히 작용할 때만 다룬다."
    view_points = (
        "- 네트워크 업그레이드, 로드맵, 파트너십 이행 여부\n"
        "- 토큰 공급: 언락, 발행·소각, 스테이킹\n"
        "- 온체인 활동, 생태계 성장, 경쟁 프로젝트 대비 위치\n"
        "- 규제, 거래소 상장·폐지, 보안 사고"
    )
    output_fields = (
        "- 토큰 수급 요인:\n"
        "- 경쟁 프로젝트 대비 강점·약점:"
    )

    def main(self):

        try:
            
            self.execute_report()

        except Exception as e:
            self.log.info(f"class : {self.__class__.__name__}, error : {str(e)}")
