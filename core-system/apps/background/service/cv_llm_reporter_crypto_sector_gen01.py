from background.middlewares.service_handler import ServiceHandler
from background.modules.llm_request import LlmRequestModule
from background.modules.log import Log
from background.modules.slack import Slack

import os


class CVLlmReporterCryptoSectorGen01(ServiceHandler):
    """
    Service Name : 암호화폐 섹터 리포터
    Generation : 01

    Desc :
    - 해당 섹터의 성장 동력과 자금 순환. 개별 코인은 섹터를 대표하는 예시로만 언급한다.
    - research_keyword(category='crypto_sector') 키워드를 LlmRequestModule 로 리서치해 Slack으로 전송한다.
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
                category="crypto_sector",
                report_title="암호화폐 섹터 리포트",
                role="당신은 암호화폐 섹터(테마) 애널리스트다. 실사용과 일시적 테마를 구분해서 답한다.",
                focus="해당 섹터의 성장 동력과 자금 순환. 개별 코인은 섹터를 대표하는 예시로만 언급한다.",
                view_points=(
                    "- 섹터의 서사(내러티브)와 현재 관심 단계(초기/과열/냉각)\n"
                    "- TVL, 사용자, 수수료 등 실사용 지표\n"
                    "- 섹터를 주도하는 프로젝트와 최근 구도 변화\n"
                    "- 다른 섹터로의 자금 순환 가능성"
                ),
                output_fields=(
                    "- 관심 단계:\n"
                    "- 대표 코인:"
                ),
                keywords=self.service_options.get("keywords"),
            )

            if report:
                self.slack.post_msg(report)

        except Exception as e:
            self.log.info(f"class : {self.__class__.__name__}, error : {str(e)}")
