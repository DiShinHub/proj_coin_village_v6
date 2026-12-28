from background.middlewares.service_handler import ServiceHandler
from background.modules.llm_request import LlmRequestModule
from background.modules.log import Log
from background.modules.slack import Slack

import os


class CVLlmReporterNasdakOverallGen01(ServiceHandler):
    """
    Service Name : 나스닥 시장 총괄 리포터
    Generation : 01

    Desc :
    - 나스닥 지수 전반. 개별 종목은 지수 비중이 큰 빅테크만 다룬다.
    - research_keyword(category='nasdaq_overall') 키워드를 LlmRequestModule 로 리서치해 Slack으로 전송한다.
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
                category="nasdaq_overall",
                report_title="나스닥 시장 총괄 리포트",
                role="당신은 미국 증시 전략가다. 금리, 이익, 심리를 중심으로 지수 방향을 판단한다.",
                focus="나스닥 지수 전반. 개별 종목은 지수 비중이 큰 빅테크만 다룬다.",
                view_points=(
                    "- 연준 정책과 국채금리가 성장주에 미치는 영향\n"
                    "- 빅테크 이익과 AI 설비투자의 지속성\n"
                    "- 지수 집중도와 시장 폭(breadth)\n"
                    "- 밸류에이션, 변동성(VIX), 투자심리"
                ),
                output_fields=(
                    "- 지수 방향(상방/중립/하방):\n"
                    "- 쏠림·과열 여부:"
                ),
                keywords=self.service_options.get("keywords"),
            )

            if report:
                self.slack.post_msg(report)

        except Exception as e:
            self.log.info(f"class : {self.__class__.__name__}, error : {str(e)}")
