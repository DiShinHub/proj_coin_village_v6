from background.middlewares.service_handler import ServiceHandler
from background.modules.llm_request import LlmRequestModule
from background.modules.log import Log
from background.modules.slack import Slack

import os


class CVLlmReporterKospiSectorGen01(ServiceHandler):
    """
    Service Name : 코스피 섹터 리포터
    Generation : 01

    Desc :
    - 해당 국내 업종의 업황과 정책. 개별 종목은 대표 예시로만 언급한다.
    - research_keyword(category='kospi_sector') 키워드를 LlmRequestModule 로 리서치해 Slack으로 전송한다.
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
                category="kospi_sector",
                report_title="코스피 섹터 리포트",
                role="당신은 국내 산업(업종) 애널리스트다. 업황 사이클을 중심으로 답한다.",
                focus="해당 국내 업종의 업황과 정책. 개별 종목은 대표 예시로만 언급한다.",
                view_points=(
                    "- 업황 사이클 위치(회복/호황/둔화/침체)\n"
                    "- 수요, 가격, 재고, 수주 등 선행 지표\n"
                    "- 국내외 정책, 보조금, 관세의 영향\n"
                    "- 해외 경쟁사 대비 경쟁력과 업종 내 대표 종목"
                ),
                output_fields=(
                    "- 업황 사이클:\n"
                    "- 대표 종목:"
                ),
                keywords=self.service_options.get("keywords"),
            )

            if report:
                self.slack.post_msg(report)

        except Exception as e:
            self.log.info(f"class : {self.__class__.__name__}, error : {str(e)}")
