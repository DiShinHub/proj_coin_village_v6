from background.middlewares.service_handler import ServiceHandler
from background.modules.llm_request import LlmRequestModule
from background.modules.log import Log
from background.modules.slack import Slack

import os


class CVLlmReporterKospiOverallGen01(ServiceHandler):
    """
    Service Name : 코스피 시장 총괄 리포터
    Generation : 01

    Desc :
    - 코스피 지수 전반과 국내 증시 환경. 개별 종목은 지수에 큰 영향을 줄 때만 다룬다.
    - research_keyword(category='kospi_overall') 키워드를 LlmRequestModule 로 리서치해 Slack으로 전송한다.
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
                category="kospi_overall",
                report_title="코스피 시장 총괄 리포트",
                role="당신은 국내 증시 전략가다. 수급, 환율, 정책을 중심으로 지수 방향을 판단한다.",
                focus="코스피 지수 전반과 국내 증시 환경. 개별 종목은 지수에 큰 영향을 줄 때만 다룬다.",
                view_points=(
                    "- 외국인·기관·개인 수급의 방향\n"
                    "- 원/달러 환율, 한국은행 금리, 수출 경기\n"
                    "- 정부 증시 정책과 제도 변화\n"
                    "- 지수 이익 전망과 밸류에이션, 미국 증시와의 연동"
                ),
                output_fields=(
                    "- 지수 방향(상방/중립/하방):\n"
                    "- 수급 주체 동향:"
                ),
                keywords=self.service_options.get("keywords"),
            )

            if report:
                self.slack.post_msg(report)

        except Exception as e:
            self.log.info(f"class : {self.__class__.__name__}, error : {str(e)}")
