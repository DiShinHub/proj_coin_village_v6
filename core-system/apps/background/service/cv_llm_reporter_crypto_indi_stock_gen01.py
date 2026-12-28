from background.middlewares.service_handler import ServiceHandler
from background.modules.llm_request import LlmRequestModule
from background.modules.log import Log
from background.modules.slack import Slack

import os


class CVLlmReporterCryptoIndiStockGen01(ServiceHandler):
    """
    Service Name : 암호화폐 개별 종목 리포터
    Generation : 01

    Desc :
    - 해당 코인의 프로젝트 자체 이슈. 시장 전체 흐름은 이 코인에 특별히 작용할 때만 다룬다.
    - research_keyword(category='crypto_indi') 키워드를 LlmRequestModule 로 리서치해 Slack으로 전송한다.
    """

    def __init__(
            self,
            seq=None,
            service_options=None,
            interval_options=None,
            schedule_options=None
        ):
        super().__init__(seq, interval_options, schedule_options)

        self.log = Log(os.path.basename(__file__)).get_logger()
        self.service_options = service_options or {}

        self.slack = Slack(channel=self.service_options.get("slack_channel", "#coinvillage"))
        self.llm_request = LlmRequestModule(seq=seq, log=self.log)

    def main(self):

        try:
            # 데이터 흐름 : LlmRequestModule 호출 -> 보고서 문자열 -> Slack 전송
            report = self.llm_request.request_report(
                category="crypto_indi",
                report_title="암호화폐 개별 종목 리포트",
                role="당신은 암호화폐 프로젝트 애널리스트다. 온체인 근거와 토큰 구조를 중시하고 과장 없이 답한다.",
                focus="해당 코인의 프로젝트 자체 이슈. 시장 전체 흐름은 이 코인에 특별히 작용할 때만 다룬다.",
                view_points=(
                    "- 네트워크 업그레이드, 로드맵, 파트너십 이행 여부\n"
                    "- 토큰 공급: 언락, 발행·소각, 스테이킹\n"
                    "- 온체인 활동, 생태계 성장, 경쟁 프로젝트 대비 위치\n"
                    "- 규제, 거래소 상장·폐지, 보안 사고"
                ),
                output_fields=(
                    "- 토큰 수급 요인:\n"
                    "- 경쟁 프로젝트 대비 강점·약점:"
                ),
                keywords=self.service_options.get("keywords"),
            )

            if report:
                self.slack.post_msg(report)

        except Exception as e:
            self.log.info(f"class : {self.__class__.__name__}, error : {str(e)}")
