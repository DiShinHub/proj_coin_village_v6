from background.middlewares.service_handler import ServiceHandler
from background.modules.llm_request import LlmRequestModule
from background.modules.log import Log
from background.modules.slack import Slack

import os


class CVLlmReporterNasdakSectorGen01(ServiceHandler):
    """
    Service Name : 나스닥 섹터 리포터
    Generation : 01

    Desc :
    - 해당 미국 산업의 수요와 경쟁 구도. 개별 종목은 대표 예시로만 언급한다.
    - research_keyword(category='nasdaq_sector') 키워드를 LlmRequestModule 로 리서치해 Slack으로 전송한다.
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
                category="nasdaq_sector",
                report_title="나스닥 섹터 리포트",
                role="당신은 미국 기술 산업 섹터 애널리스트다. 구조적 성장과 경기 순환을 구분해서 답한다.",
                focus="해당 미국 산업의 수요와 경쟁 구도. 개별 종목은 대표 예시로만 언급한다.",
                view_points=(
                    "- 수요 동력과 고객사의 투자 계획\n"
                    "- 공급 제약, 가격 경쟁, 기술 전환\n"
                    "- 규제와 대중국 수출 통제 영향\n"
                    "- 섹터 내 주도 종목과 자금 순환"
                ),
                output_fields=(
                    "- 성장 단계:\n"
                    "- 대표 종목:"
                ),
                keywords=self.service_options.get("keywords"),
            )

            if report:
                self.slack.post_msg(report)

        except Exception as e:
            self.log.info(f"class : {self.__class__.__name__}, error : {str(e)}")
