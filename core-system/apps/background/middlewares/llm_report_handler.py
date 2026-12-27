from background.middlewares.service_handler import ServiceHandler
from background.modules.log import Log
from background.modules.slack import Slack
from background.modules.openai_client import OpenAiClient
from background.functions.common_function import generate_now_date

from background.dao.research_keyword_dao import ResearchKeywordDao
from background.dao.research_keyword_result_dao import KeywordResearchResultDao

# 모든 LLM 리포터에 공통으로 붙는 작성 원칙
COMMON_RULES = """**작성 원칙**
- 최신 확인이 필요한 내용에는 (확인 필요)를 붙이고, 근거가 되는 정보의 시점을 함께 적는다.
- 확인된 사실과 당신의 해석·추정을 구분해서 쓴다.
- 일반론, 홍보성 소식, 근거 없는 가격 전망은 제외한다.
- 핵심 이슈는 1~2개만 선정한다. 의미 있는 이슈가 없으면 '특이사항 없음'으로 보고한다.
- 핵심 이슈에 대해 1,2줄로 정리해서 쓴다.
- Slack 메시지이므로 굵은 글씨는 *한 개의 별표*로 표기하고 표와 # 제목은 쓰지 않는다."""

# 이슈 1개의 공통 출력 형식. 서비스별 추가 항목(output_fields)은 뒤에 붙는다
COMMON_FORMAT = """[이슈 제목]
- 구분: 호재 / 악재 / 중립 / 잠재적 변수
- 중요도: 높음 / 보통 / 낮음
- 단기 스코어(0~6개월): 1~10 (1은 강한 악재, 10은 강한 호재)
- 장기 스코어(6개월~1년): 1~10
- 핵심 내용:
- 호재 및 악재 분석:
- 리스크 및 모니터링 요소:"""


class LlmReportHandler(ServiceHandler):
    """
    description : LLM 키워드 리포트 공통 처리

    데이터 흐름
    research_keyword(category) -> 프롬프트 생성 -> LLM -> research_keyword_result 저장 -> Slack 전송

    서비스에서 override 하는 값
    - category      : research_keyword.category 값
    - report_title  : Slack 보고서 제목
    - role          : LLM 역할(system 프롬프트)
    - focus         : 조사 범위
    - view_points   : 분석 관점
    - output_fields : 이슈별 추가 출력 항목
    """

    category = None
    report_title = None
    role = None
    focus = None
    view_points = None
    output_fields = None

    # 응답이 중간에 잘리지 않도록 OpenAiClient 기본값(800)보다 크게 지정
    max_tokens = 2000

    def __init__(
            self,
            seq=None,
            service_options=None,
            interval_options=None,
            schedule_options=None
        ):
        ServiceHandler.__init__(self, seq=seq, interval_options=interval_options, schedule_options=schedule_options)

        # 로그는 서비스 파일 이름별로 남긴다
        self.log = Log(self.__class__.__module__.split(".")[-1]).get_logger()
        self.service_options = service_options or {}

        self.openai_client = OpenAiClient()
        self.slack = Slack(channel=self.service_options.get("slack_channel", "#coinvillage"))

        self.research_keyword_dao = ResearchKeywordDao()
        self.research_keyword_result_dao = KeywordResearchResultDao()

    def execute_report(self):

        keywords = self.get_keywords()
        if not keywords:
            self.log.info(f"class : {self.__class__.__name__}, category : {self.category}, 활성화된 관심 키워드가 없습니다.")
            return

        # 키워드 1개당 LLM 1회 호출, 결과는 보고서 섹션으로 모은다
        report_sections = []
        for keyword in keywords:
            report_section = self.research_keyword(keyword)
            report_sections.append(report_section)

        report = f":mag: *{self.report_title}* ({generate_now_date()})\n\n" + "\n\n".join(report_sections)
        self.slack.post_msg(report)

    def get_keywords(self):

        # service_options.keywords 가 있으면 우선, 없으면 research_keyword 에서 category 로 조회
        keywords = self.service_options.get("keywords")
        if keywords:
            return keywords

        keywords = []
        keyword_rows = self.research_keyword_dao.get_active_keywords(self.category)
        for row in keyword_rows:
            keywords.append(row["keyword"])

        return keywords

    def build_question(self, keyword):

        return (
            f"'{keyword}'에 대한 리서치를 수행해줘.\n"
            f"기준일: {generate_now_date()}\n\n"
            f"**조사 범위**\n{self.focus}\n\n"
            f"**분석 관점**\n{self.view_points}\n\n"
            f"{COMMON_RULES}\n\n"
            f"**출력 형식**\n{COMMON_FORMAT}\n{self.output_fields}"
        )

    def research_keyword(self, keyword):

        question = self.build_question(keyword)

        # 조회에 실패해도 중단하지 않고 실패 사유를 결과로 남긴다
        try:
            answer = self.openai_client.ask(prompt=question, system=self.role, max_tokens=self.max_tokens)

        except Exception as e:
            answer = f"(조회 실패 : {str(e)})"
            self.log.info(f"class : {self.__class__.__name__}, keyword : {keyword}, error : {str(e)}")

        # self.research_keyword_result_dao.insert({
        #     "runnable_service_seq": self.seq,
        #     "keyword": keyword,
        #     "question": question,
        #     "result_txt": answer,
        #     "reg_member_seq": 0,
        #     "mod_member_seq": 0,
        # })
        # return f"*{keyword}*\n{answer}"
