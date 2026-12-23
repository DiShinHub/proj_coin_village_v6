from background.modules.postgres import *
import json

def _escape(val):
    return str(val).replace("'", "''")

class KeywordResearchResultDao:

    def __init__(self):
        self.postgres = Postgres()

    def insert(self, params):

        result_json = "NULL"
        if params.get("result_json"):
            result_json = f"""'{_escape(json.dumps(params["result_json"], ensure_ascii=False))}'::jsonb"""

        query = f"""
            INSERT INTO research_keyword_result
            (
                runnable_service_seq,
                keyword,
                question,
                result_txt,
                result_json,
                reg_dt,
                reg_member_seq,
                mod_dt,
                mod_member_seq
            )
            VALUES
            (
                {params.get("runnable_service_seq", "NULL")},
                '{_escape(params.get("keyword"))}',
                '{_escape(params.get("question"))}',
                '{_escape(params.get("result_txt"))}',
                {result_json},
                now(),
                {params.get("reg_member_seq", 0)},
                now(),
                {params.get("mod_member_seq", 0)}
            )
        """
        return self.postgres.execute_query_with_commit(query)

    def gets_by_keyword(self, keyword, row_count=10):

        query = f"""
            SELECT
                seq,
                runnable_service_seq,
                keyword,
                question,
                result_txt,
                result_json,
                reg_dt
            FROM research_keyword_result
            WHERE keyword = '{_escape(keyword)}'
            ORDER BY seq DESC
            LIMIT {row_count}
        """
        return self.postgres.read_all(query)
