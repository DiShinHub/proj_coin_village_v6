from background.middlewares.service_handler import ServiceHandler
from background.modules.llm_request import LlmRequestModule
from background.modules.log import Log
from background.modules.slack import Slack

import os


class CVLlmReporterMassiveGeopoliticGen01(ServiceHandler):
    """
    Service Name : 지정학 리포터
    Generation : 01

    Desc :
    - 분쟁, 제재, 관세·무역 갈등, 선거, 에너지·공급망 차질. 시장에 영향이 없는 외교 행사는 제외한다.
    - research_keyword(category='geopolitics') 키워드를 LlmRequestModule 로 리서치해 Slack으로 전송한다.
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
                category="geopolitics",
                report_title="지정학 리포트",
                role="당신은 지정학 리스크 애널리스트다. 정치적 주장과 확인된 사실을 구분하고 시나리오로 답한다.",
                focus="분쟁, 제재, 관세·무역 갈등, 선거, 에너지·공급망 차질. 시장에 영향이 없는 외교 행사는 제외한다.",
                view_points=(
                    "- 당사국의 이해관계와 현재 긴장 단계\n"
                    "- 완화/현상유지/확전 시나리오와 각 가능성\n"
                    "- 유가, 환율, 공급망, 위험자산에 미치는 영향\n"
                    "- 상황 전환을 알리는 신호와 일정"
                ),
                output_fields=(
                    "- 시나리오(완화/유지/확전)와 가능성:\n"
                    "- 영향받는 자산·산업:"
                ),
                keywords=self.service_options.get("keywords"),
            )

            if report:
                self.slack.post_msg(report)

        except Exception as e:
            self.log.info(f"class : {self.__class__.__name__}, error : {str(e)}")
