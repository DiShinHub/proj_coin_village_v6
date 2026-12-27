from background.modules.postgres import *

def _escape(val):
    return str(val).replace("'", "''")

class ResearchKeywordDao:

    def __init__(self):
        self.postgres = Postgres()

    def get_active_keywords(self, category=None):

        # category 를 주면 해당 분류의 키워드만, 없으면 전체 활성 키워드를 조회
        category_clause = ""
        if category:
            category_clause = f"AND category = '{_escape(category)}'"

        query = f"""
            SELECT
                seq,
                keyword,
                category,
                activate_yn,
                reg_dt,
                mod_dt
            FROM research_keyword
            WHERE activate_yn = 'Y'
            {category_clause}
            ORDER BY seq ASC;
        """
        return self.postgres.read_all(query)

    def insert(self, keyword, category):

        query = f"""
            INSERT INTO research_keyword
            (keyword, category, activate_yn, reg_dt, mod_dt)
            VALUES
            ('{_escape(keyword)}', '{_escape(category)}', 'Y', now(), now())
        """
        return self.postgres.execute_query_with_commit(query)

    def deactivate(self, seq):

        query = f"""
            UPDATE research_keyword
            SET activate_yn = 'N', mod_dt = now()
            WHERE seq = {seq}
        """
        return self.postgres.execute_query_with_commit(query)
