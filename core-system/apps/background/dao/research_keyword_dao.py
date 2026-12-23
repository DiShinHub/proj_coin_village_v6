from background.modules.postgres import *

def _escape(val):
    return str(val).replace("'", "''")

class ResearchKeywordDao:

    def __init__(self):
        self.postgres = Postgres()

    def get_active_keywords(self):

        query = """
            SELECT
                seq,
                keyword,
                activate_yn,
                reg_dt,
                mod_dt
            FROM research_keyword
            WHERE activate_yn = 'Y'
            ORDER BY seq ASC;
        """
        return self.postgres.read_all(query)

    def insert(self, keyword):

        query = f"""
            INSERT INTO research_keyword
            (keyword, activate_yn, reg_dt, mod_dt)
            VALUES
            ('{_escape(keyword)}', 'Y', now(), now())
        """
        return self.postgres.execute_query_with_commit(query)

    def deactivate(self, seq):

        query = f"""
            UPDATE research_keyword
            SET activate_yn = 'N', mod_dt = now()
            WHERE seq = {seq}
        """
        return self.postgres.execute_query_with_commit(query)
