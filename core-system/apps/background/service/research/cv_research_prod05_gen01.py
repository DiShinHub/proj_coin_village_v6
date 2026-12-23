from background.middlewares.service_handler import ServiceHandler
from background.modules.log import Log
from background.modules.slack import Slack
from background.modules.openai_client import OpenAiClient
from background.functions.common_function import generate_now_date

from background.dao.research_keyword_dao import ResearchKeywordDao
from background.dao.research_keyword_result_dao import KeywordResearchResultDao

import os

class CvResearchProd05Gen01(ServiceHandler):
    """
    Service Name : CvResearchProd05Gen01
    Generation : 01

    Desc :
    - research_keyword 테이블의 관심 키워드 목록을 기반으로 ChatGPT에 반복 질의
    - 질의 결과를 research_keyword_result 테이블에 적재
    - 전체 결과를 보고서 형태로 묶어 Slack 채널로 전송
    """

    def __init__(
            self,
            seq=None,
            service_options=None,
            interval_options=None,
            schedule_options=None
        ):
        ServiceHandler.__init__(self, schedule_options=schedule_options, interval_options=interval_options)

        self.log = Log(os.path.basename(__file__)).get_logger()
        self.seq = seq
        self.service_options = service_options or {}

        self.openai_client = OpenAiClient()
        self.slack = Slack(channel=self.service_options.get("slack_channel", "#coinvillage"))

        self.research_keyword_dao = ResearchKeywordDao()
        self.research_keyword_result_dao = KeywordResearchResultDao()

    def main(self):

        try:
            keywords = self.service_options.get("keywords")
            if not keywords:
                keyword_rows = self.research_keyword_dao.get_active_keywords()
                keywords = [row["keyword"] for row in keyword_rows]

            if not keywords:
                self.log.info(f"class : {self.__class__.__name__}, 활성화된 관심 키워드가 없습니다.")
                return

            report_sections = []
            for keyword in keywords:
                report_section = self.research_keyword(keyword)
                report_sections.append(report_section)

            report = f":mag: *키워드 리서치 보고서* ({generate_now_date()})\n\n" + "\n\n".join(report_sections)
            self.slack.post_msg(report)

        except Exception as e:
            self.log.info(f"class : {self.__class__.__name__}, error : {str(e)}")

    def research_keyword(self, keyword):

        question = (
            f"""
'{keyword}'에 대한 최신 리서치를 수행해줘.

기준일: {generate_now_date()}

당신은 금융시장 전문 리서치 애널리스트다.

단순 뉴스 요약이나 일반적인 시장 동향은 제외하고, 해당 키워드와 직접적으로 연관되며 **자산 가격, 시장 경쟁력, 중장기 미래 가치에 실질적인 영향을 줄 수 있는 정보**를 우선적으로 발굴하라.

다음 관점에서 분석한다.

**1. 핵심 이슈 및 이벤트**
- 최근 발생했거나 예정된 주요 이벤트
- 해당 키워드에 대한 특화된 차별적인 변화

**2. 호재 및 악재 분석**
- 긍정적 요인(Bullish): 가격 상승이나 가치 증대에 기여할 요소
- 부정적 요인(Bearish): 가격 하락이나 경쟁력 약화로 이어질 요소
- 잠재적 호재 및 악재: 아직 가시화되지 않았지만 향후 현실화될 가능성이 있는 변수

**3. 단기 가치 및 경쟁력**
- 향후 0개월~6개월 사이 가치 변화에 영향을 줄 핵심 변수
- 가격 영향력 평가: 높음 / 보통 / 낮음

**4. 미래 가치 및 경쟁력**
- 향후 6개월~1년 사이 가치 변화에 영향을 줄 핵심 변수
- 가격 영향력 평가: 높음 / 보통 / 낮음

**5. 리스크 및 모니터링 요소**
- 향후 반드시 확인해야 할 주요 일정과 지표
- 현재 시장이 간과하고 있을 가능성이 있는 위험 요소

**출력 원칙**
- 투자 판단에 의미가 있는 핵심 내용만 1~2개 선정한다.
- 일반적인 시장 뉴스, 반복되는 홍보성 소식, 의미 없는 가격 전망은 제외한다.
- 확인된 사실과 애널리스트의 해석 및 추정을 명확하게 구분한다.
- 구체적인 수치, 일정, 공식 발표 및 신뢰할 수 있는 출처를 우선한다.
- 확인되지 않은 정보는 사실처럼 서술하지 않는다.
- 특별한 신규 이슈가 없다면 억지로 이슈를 만들지 말고 '특이사항 없음'으로 보고한다.

**최종 출력 형식**
각 이슈를 다음 형식으로 작성한다.

[이슈 제목]
- 구분: 호재 / 악재 / 중립 / 잠재적 변수
- 중요도: 높음 / 보통 / 낮음
- 단기 스코어: 1~10 (1은 악재, 10은 호재)
- 장기 스코어: 1~10
**핵심 이슈 및 이벤트**
**호재 및 악재 분석**
**리스크 및 모니터링 요소**
"""
        )

        try:
            answer = self.openai_client.ask(
                prompt=question,
                system="당신은 금융 시장 리서치 애널리스트입니다. 과장 없이 객관적으로 답합니다.",
            )

        except Exception as e:
            answer = f"(조회 실패 : {str(e)})"
            self.log.info(f"class : {self.__class__.__name__}, keyword : {keyword}, error : {str(e)}")

        self.research_keyword_result_dao.insert({
            "runnable_service_seq": self.seq,
            "keyword": keyword,
            "question": question,
            "result_txt": answer,
            "reg_member_seq": 0,
            "mod_member_seq": 0,
        })
        return f"*{keyword}*\n{answer}"
