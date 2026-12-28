from background.modules.log import system_module_log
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


class LlmRequestModule:
    """
    description : LLM 키워드 리서치 요청 모듈

    서비스의 비즈니스 로직에서 선언한 뒤, 필요한 만큼 request_report 를 호출한다.
    Slack 전송 등 결과 사용은 호출한 서비스가 결정한다.

    데이터 흐름
    research_keyword(category) -> 프롬프트 생성 -> LLM -> 보고서 문자열 반환
    """

    def __init__(self, seq=None, log=None):

        self.seq = seq
        self.log = log or system_module_log

        self.openai_client = OpenAiClient()
        self.research_keyword_dao = ResearchKeywordDao()
        self.research_keyword_result_dao = KeywordResearchResultDao()

    def request_report(
            self,
            category="",
            report_title="",
            role="",
            focus="",
            view_points="",
            output_fields="",
            keywords=None,
            max_tokens=2000
        ):
        """
        Parameters
        ----------
        category      : research_keyword.category 값
        report_title  : 보고서 제목
        role          : LLM 역할(system 프롬프트)
        focus         : 조사 범위
        view_points   : 분석 관점
        output_fields : 이슈별 추가 출력 항목
        keywords      : 직접 지정할 키워드 목록. 없으면 category 로 조회
        max_tokens    : 키워드 1개당 최대 응답 길이

        Returns
        -------
        report : 보고서 문자열. 조사할 키워드가 없으면 None
        """

        if not keywords:
            keywords = self.get_keywords(category)

        if not keywords:
            self.log.info(f"class : {self.__class__.__name__}, category : {category}, 활성화된 관심 키워드가 없습니다.")
            return None

        # 키워드 1개당 LLM 1회 호출, 결과는 보고서 섹션으로 모은다
        report_sections = []
        for keyword in keywords:
            question = self.build_question(keyword, focus, view_points, output_fields)
            report_section = self.ask_keyword(keyword, question, role, max_tokens)
            report_sections.append(report_section)

        return f":mag: *{report_title}* ({generate_now_date()})\n\n" + "\n\n".join(report_sections)

    def get_keywords(self, category):

        # category 가 비어 있으면 전체 키워드가 조회되므로 조회하지 않는다
        keywords = []
        if not category:
            return keywords

        keyword_rows = self.research_keyword_dao.get_active_keywords(category)
        for row in keyword_rows:
            keywords.append(row["keyword"])

        return keywords

    def build_question(self, keyword, focus, view_points, output_fields):

        return (
            f"'{keyword}'에 대한 리서치를 수행해줘.\n"
            f"기준일: {generate_now_date()}\n\n"
            f"**조사 범위**\n{focus}\n\n"
            f"**분석 관점**\n{view_points}\n\n"
            f"{COMMON_RULES}\n\n"
            f"**출력 형식**\n{COMMON_FORMAT}\n{output_fields}"
        )

    def ask_keyword(self, keyword, question, role, max_tokens):

        # 조회에 실패해도 중단하지 않고 실패 사유를 결과로 남긴다
        try:
            answer = self.openai_client.ask(prompt=question, system=role, max_tokens=max_tokens)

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
        return f"*{keyword}*\n{answer}"
