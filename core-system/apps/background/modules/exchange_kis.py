from background.modules.log import system_module_log
from background.config.config import Config
from background.decorations.try_again import try_again
from background.decorations.cache_data import cache_data

from background.modules.exchange__calculator import ExChangeCalculator
from background.modules.exchange__derived import ExChangeDerived

import pandas as pd
import requests

from datetime import datetime, timedelta
import inspect

class ExChangeKIS(ExChangeDerived, ExChangeCalculator):
    """
    description : 한국투자증권(KIS) Open API - 국내주식

    ticker 는 6자리 종목코드 (예: 삼성전자 "005930")
    """

    BASE_URL = "https://openapi.koreainvestment.com:9443"   # 실전투자 도메인
    TIMEOUT = 10
    max_count = 100                                         # 기간별 시세 1회 조회 상한
    TOKEN_TTL = 60 * 60 * 23                                # 토큰 유효기간(24시간)보다 짧게 캐싱

    def __init__(self):
        super().__init__()
        self.log = system_module_log
        config = Config()

        self.app_key, self.secret_key = config.set_kis()
        self.account_no = config.set_kis_account()

        self.ticker = None
        self.paper_trading = True # set_paper_trading(False) 를 호출해야 실제 주문이 나간다.

    def set_ticker(self, ticker):
        self.ticker = ticker
        return True

    def get_ticker(self):
        return self.ticker

    def set_paper_trading(self, paper_trading:bool=True):
        self.paper_trading = paper_trading

    """
    auth / request
    """
    @cache_data(key_template="{class_name}|{func_name}", ttl=TOKEN_TTL)
    def get_access_token(self):
        """
        def description : 접근토큰 조회

        cache_data 가 Redis에 보관하므로 TTL 동안은 발급 API를 호출하지 않는다.
        KIS는 토큰 발급을 1분에 1회로 제한하므로 TTL을 짧게 잡지 않는다.
        """
        response = requests.post(
            f"{self.BASE_URL}/oauth2/tokenP",
            json={
                "grant_type": "client_credentials",
                "appkey": self.app_key,
                "appsecret": self.secret_key
            },
            timeout=self.TIMEOUT
        )
        body = response.json()

        token = body.get("access_token")
        if not token:
            raise Exception(f"KIS 토큰 발급 실패 : {body.get('error_code')} {body.get('error_description')}")

        return token

    def request_api(self, method, path, tr_id, params=None, body=None, tr_cont=""):
        """
        def description : KIS REST 공통 호출

        Returns
        -------
        result : 응답 본문(dict)
        tr_cont : 연속조회 여부 헤더 값
        """
        headers = {
            "content-type": "application/json; charset=utf-8",
            "authorization": f"Bearer {self.get_access_token()}",
            "appkey": self.app_key,
            "appsecret": self.secret_key,
            "tr_id": tr_id,
            "tr_cont": tr_cont,
            "custtype": "P"
        }
        response = requests.request(
            method,
            f"{self.BASE_URL}{path}",
            headers=headers,
            params=params,
            json=body,
            timeout=self.TIMEOUT
        )
        result = response.json()

        # rt_cd "0" 이 정상
        if result.get("rt_cd") != "0":
            raise Exception(f"KIS API 실패 : tr_id={tr_id}, {result.get('msg_cd')} {result.get('msg1')}")

        return result, response.headers.get("tr_cont", "")

    """
    prices & charts
    """
    @try_again(num=4)
    def get_current_price(self):
        """
        def description : 현재가 조회 (장 마감 후에는 마지막 체결가)

        Returns
        -------
        current_price : 현재가(int, 원)
        """
        result, tr_cont = self.request_api(
            "GET",
            "/uapi/domestic-stock/v1/quotations/inquire-price",
            "FHKST01010100",
            params={
                "FID_COND_MRKT_DIV_CODE": "J",
                "FID_INPUT_ISCD": self.ticker
            }
        )
        current_price = int(result["output"]["stck_prpr"])

        # 없는 종목코드는 정상 응답에 0이 내려온다
        if current_price <= 0:
            raise Exception(f"현재가를 확인할 수 없습니다. ticker : {self.ticker}")

        return current_price

    @try_again(num=4)
    def get_ohlcv(self, interval="1d", date=None, count=100):
        """
        def description : 일/주/월봉 원본 데이터 조회 (최대 100개, 분봉 미지원)

        Parameters
        ----------
        interval : str
            캔들 간격 (기본값: '1d')
            ex) '1d', '1w', '1M' (day, week, month 도 가능)
        date : str or datetime
            기준 날짜 (해당 시점까지 조회)
        count : int
            조회할 캔들 수

        Returns
        -------
        klines : KIS 응답 리스트 (과거 -> 최신 순)
        """
        # KIS interval 맵핑
        interval_map = {
            "1d": "D",
            "1w": "W",
            "1M": "M",
            "day": "D",
            "week": "W",
            "month": "M"
        }
        if interval not in interval_map:
            raise ValueError(f"Unknown interval: {interval}")
        
        period_code = interval_map[interval]

        # 기준 시점 계산
        if not date:
            date = datetime.now()

        elif isinstance(date, str):
            date = datetime.fromisoformat(date)

        # 휴장일을 감안해 1봉당 조회 일수를 넉넉히 잡는다
        period_days = {"D": 2, "W": 8, "M": 32}
        start_date = date - timedelta(days=period_days[period_code] * count + 14)

        # 데이터 조회
        result, tr_cont = self.request_api(
            "GET",
            "/uapi/domestic-stock/v1/quotations/inquire-daily-itemchartprice",
            "FHKST03010100",
            params={
                "FID_COND_MRKT_DIV_CODE": "J",
                "FID_INPUT_ISCD": self.ticker,
                "FID_INPUT_DATE_1": start_date.strftime("%Y%m%d"),
                "FID_INPUT_DATE_2": date.strftime("%Y%m%d"),
                "FID_PERIOD_DIV_CODE": period_code,
                "FID_ORG_ADJ_PRC": "0"                      # 수정주가
            }
        )

        # 응답은 최신순이므로 뒤에서부터 담는다
        klines = []
        for item in reversed(result.get("output2", [])):
            if item.get("stck_bsop_date"):
                klines.append(item)

        return klines[-count:]

    def get_ohlcv_df(self, interval, date, count):
        return self.form_ohlcv(self.get_ohlcv(interval, date, count))

    @try_again(num=4)
    def set_ohlcv(self, interval="1d", date=None, count=100):
        klines = self.get_ohlcv(interval, date, count)
        self.df = self.form_ohlcv(klines)
        return self.df

    def form_ohlcv(self, klines):

        # cv 공용 포맷으로 변경
        df = pd.DataFrame(klines, columns=[
            "stck_bsop_date", "stck_oprc", "stck_hgpr", "stck_lwpr", "stck_clpr", "acml_vol"
        ])
        df.columns = ["date", "open", "high", "low", "close", "volume"]

        # ohlcv 추출
        df[["open", "high", "low", "close", "volume"]] = df[["open", "high", "low", "close", "volume"]].astype(float)

        # date(YYYYMMDD) → datetime, open_time(ms) 변환
        df["datetime"] = pd.to_datetime(df["date"], format="%Y%m%d")
        df["open_time"] = df["datetime"].astype("int64") // 10**6

        df = df[["open_time", "open", "high", "low", "close", "volume", "datetime"]]
        df = df.set_index("open_time")

        return df

    """
    balance
    """
    def get_account(self):
        # KIS_ACCOUNT_NO "12345678-01" -> ("12345678", "01")
        account_no = (self.account_no or "").replace("-", "")
        if len(account_no) != 10:
            raise Exception("KIS_ACCOUNT_NO 가 없거나 형식이 다릅니다. (계좌 8자리-상품코드 2자리)")

        return account_no[:8], account_no[8:]

    def inquire_balance(self):
        """
        def description : 계좌 잔고 조회

        Returns
        -------
        holdings : 보유 종목 리스트(output1)
        summary : 계좌 요약(output2)
        """
        cano, product_code = self.get_account()

        holdings = []
        summary = {}
        context_fk = ""
        context_nk = ""
        tr_cont = ""

        # 보유 종목이 많으면 나눠서 내려오므로 연속조회 (최대 10회)
        for page in range(10):
            result, next_cont = self.request_api(
                "GET",
                "/uapi/domestic-stock/v1/trading/inquire-balance",
                "TTTC8434R",
                params={
                    "CANO": cano,
                    "ACNT_PRDT_CD": product_code,
                    "AFHR_FLPR_YN": "N",
                    "OFL_YN": "",
                    "INQR_DVSN": "02",
                    "UNPR_DVSN": "01",
                    "FUND_STTL_ICLD_YN": "N",
                    "FNCG_AMT_AUTO_RDPT_YN": "N",
                    "PRCS_DVSN": "00",
                    "CTX_AREA_FK100": context_fk,
                    "CTX_AREA_NK100": context_nk
                },
                tr_cont=tr_cont
            )
            holdings.extend(result.get("output1", []))
            if result.get("output2"):
                summary = result["output2"][0]

            if next_cont not in ("M", "F"):
                break

            context_fk = result.get("ctx_area_fk100", "")
            context_nk = result.get("ctx_area_nk100", "")
            tr_cont = "N"

        return holdings, summary

    @try_again(num=4)
    def get_krw_balance(self):
        """
        def description : 예수금 조회
        """
        if self.paper_trading == True:
            krw_balance = 100000000
            return krw_balance

        holdings, summary = self.inquire_balance()
        return float(summary.get("dnca_tot_amt", 0))

    @try_again(num=4)
    def get_all_my_balance(self):
        """
        def description : 전체 보유 종목 조회

        Returns
        -------
        balance_list : [{"ticker": 종목코드, "balance": 보유수량, "avg_price": 평단}]
        """
        holdings, summary = self.inquire_balance()

        balance_list = []
        for holding in holdings:
            balance_list.append({
                "ticker": holding["pdno"],
                "balance": float(holding["hldg_qty"]),
                "avg_price": float(holding["pchs_avg_pric"])
            })

        return balance_list

    def get_ticker_balance(self):
        """
        def description : 현재 ticker 의 보유 수량
        """
        for my_balance in self.get_all_my_balance():
            if my_balance["ticker"] == self.ticker:
                return my_balance["balance"]

        return 0

    def get_avg_price(self):
        """
        def description : 현재 ticker 의 평단
        """
        for my_balance in self.get_all_my_balance():
            if my_balance["ticker"] == self.ticker:
                return my_balance["avg_price"]

        return 0

    """
    trade
    주문은 중복 체결을 막기 위해 재시도(try_again)를 적용하지 않는다.
    """
    def buy_stock(self, krw_order):
        """
        def description : 시장가 매수

        Parameters
        ----------
        krw_order : 주문 금액(원). 현재가로 나눈 정수 수량을 주문한다.

        Returns
        -------
        buy_result : 주문 결과(dict). 1주 가격보다 작은 금액이면 None
        """
        quantity = int(krw_order // self.get_current_price())
        if quantity < 1:
            self.log.info(f"class : {self.__class__.__name__}, ticker : {self.ticker}, 주문 금액이 1주 가격보다 작습니다. : {krw_order}")
            return None

        # TTTC0012U : 국내주식 현금 매수
        return self.order_cash("TTTC0012U", "bid", quantity)

    def sell_stock(self, quantity="all"):
        """
        def description : 시장가 매도

        Parameters
        ----------
        quantity : 매도 수량(주). "all" 이면 전량. (금액이 아니라 수량)
        """
        if quantity == "all":
            quantity = self.get_ticker_balance()

        quantity = int(quantity)
        if quantity < 1:
            self.log.info(f"class : {self.__class__.__name__}, ticker : {self.ticker}, 매도할 수량이 없습니다.")
            return None

        # TTTC0011U : 국내주식 현금 매도
        return self.order_cash("TTTC0011U", "ask", quantity)

    def order_cash(self, tr_id, side, quantity):

        order_result = {
            "uuid": "paper_trading",
            "side": side,
            "ord_type": "market",
            "market": self.ticker,
            "volume": str(quantity)
        }

        # 모의 매매는 API를 호출하지 않고 결과 형식만 돌려준다
        if self.paper_trading != False:
            return order_result

        cano, product_code = self.get_account()
        try:
            result, tr_cont = self.request_api(
                "POST",
                "/uapi/domestic-stock/v1/trading/order-cash",
                tr_id,
                body={
                    "CANO": cano,
                    "ACNT_PRDT_CD": product_code,
                    "PDNO": self.ticker,
                    "ORD_DVSN": "01",           # 시장가
                    "ORD_QTY": str(quantity),
                    "ORD_UNPR": "0",
                    "EXCG_ID_DVSN_CD": "KRX"
                }
            )

        except Exception as e:
            self.log.info(f"class : {self.__class__.__name__}, method : {inspect.currentframe().f_code.co_name}, error : {str(e)}")
            raise

        order_result["uuid"] = result["output"]["ODNO"]     # 주문번호
        return order_result
