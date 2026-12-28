from background.middlewares.service_handler import ServiceHandler
from background.modules.llm_request import LlmRequestModule
from background.modules.log import Log
from background.modules.slack import Slack

import os


class CVLlmReporterMyPortFolioGen01(ServiceHandler):
    """
    Service Name : 내 포트폴리오 분석 
    Generation : 01

    Desc :
    - 나의 포트폴리오를 시장 자료대비 분석한다 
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
            # 데이터 로드
            ## 보유자산(가상자산) 
            ## 보유자산(kospi)
            ## 보유자산(nasdak)
            
            # 기본 데이터 산출 (for 모든자산 )
            ## 현재가/1일전 대비 등락
            ## 현재가/2일전 대비 등락
            ## 현재가/3일전 대비 등락
            ## 현재가/4일전 대비 등락
            ## 현재가/1주 대비 등락
            ## 현재가/2주 대비 등락
            ## 현재가/3주 대비 등락
            ## 현재가/4주 대비 등락
            ## 현재가/1개월 대비 등락
            ## 현재가/2개월 대비 등락
            ## 현재가/3개월 대비 등락
            ## 현재가/6개월 대비 등락

            # 지표 데이터 산출
            ## 추천해봐 
              
            # LLM 인사이트/분석
            ## 위에서 뽑은 정보 토대로 (요약, why?, 추천 액션) 

            pass 

        except Exception as e:
            self.log.info(f"class : {self.__class__.__name__}, error : {str(e)}")
