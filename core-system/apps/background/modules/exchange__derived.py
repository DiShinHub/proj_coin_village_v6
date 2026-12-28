import numpy as np
import pandas as pd


class ExChangeDerived():
    """
    description : 파생변수 생성 믹스인

    사용 방법
    ----------
    class ExChangeUpbit(ExChangeDerived, ExChangeCalculator):

    데이터 흐름
    ----------
    거래소 set_ohlcv / set_ohlcvs -> self.df
    -> ExChangeCalculator 의 set_* (기술 지표 컬럼 추가)
    -> ExChangeDerived 의 set_* (지표와 OHLCV 를 조합한 파생 컬럼 추가)
    -> get_df

    작성 규칙
    ----------
    - __init__ 을 두지 않는다. self.df, self.log 는 거래소 클래스의 것을 그대로 쓴다.
    - 메소드명은 set_ 으로 시작한다. set_all_features 가 자동으로 호출하므로 인자는 모두 기본값을 둔다.
    - set_all_features 는 이름순으로 호출한다. 다른 컬럼이 필요하면 없을 때 먼저 만든다.
        if "atr" not in self.df.columns:
            self.set_atr()
    - 과거 ~ 현재 봉만 사용한다. (shift(-n), 전체 구간 평균/표준편차 금지)
    - 기간(window)의 단위는 '봉 개수'이다.
    - ExChangeCalculator 의 컬럼명/메소드명과 겹치지 않게 한다.

    값 처리
    ----------
    - 기간이 모자란 앞부분은 NaN 이다. (bollinger_squeeze, rsi_divergence 같은 flag 는 0)
    - 분모가 0 이면 NaN 이다. (고가 == 저가인 봉의 캔들 비율은 0)
    """

    """
    수익률
    """
    def set_log_return(self):
        # close -> log_return : 직전 봉 대비 로그 수익률
        close = self.df["close"].astype(float)
        self.df["log_return"] = np.log(close / close.shift(1))
        return self.df

    def set_return_multi_horizon(self):
        # close -> return_3b, return_6b, return_24b : 기간별 수익률
        close = self.df["close"].astype(float)
        for bars in (3, 6, 24):
            self.df[f"return_{bars}b"] = close / close.shift(bars) - 1
        return self.df

    """
    변동성
    """
    def set_parkinson_volatility(self, window=20):
        # high, low -> parkinson_volatility : 고저폭 기반 변동성
        high = self.df["high"].astype(float)
        low = self.df["low"].astype(float)

        # ln(high/low)^2 -> 구간 평균 / (4 ln2) -> 제곱근
        squared = np.log(high / low) ** 2
        variance = squared.rolling(window).mean() / (4 * np.log(2))
        self.df["parkinson_volatility"] = np.sqrt(variance.clip(lower=0))
        return self.df

    def set_garman_klass_volatility(self, window=20):
        # open, high, low, close -> garman_klass_volatility : OHLC 기반 변동성
        high = self.df["high"].astype(float)
        low = self.df["low"].astype(float)
        open_ = self.df["open"].astype(float)
        close = self.df["close"].astype(float)

        # 0.5 ln(high/low)^2 - (2ln2-1) ln(close/open)^2 -> 구간 평균 -> 제곱근
        term = 0.5 * np.log(high / low) ** 2 - (2 * np.log(2) - 1) * np.log(close / open_) ** 2
        variance = term.rolling(window).mean()
        self.df["garman_klass_volatility"] = np.sqrt(variance.clip(lower=0))
        return self.df

    def set_volatility_percentile(self, window=100):
        # atr_ratio -> volatility_percentile : 최근 구간에서 현재 변동성의 순위 (0~1)
        if "atr_ratio" not in self.df.columns:
            self.set_atr_ratio()

        atr_ratio = self.df["atr_ratio"].astype(float)
        self.df["volatility_percentile"] = atr_ratio.rolling(window).rank(pct=True)
        return self.df

    def set_bollinger_squeeze(self, window=100):
        # bollinger_width -> bollinger_squeeze : 밴드 폭이 좁게 수축한 상태인지 여부
        if "bollinger_width" not in self.df.columns:
            self.set_bollinger_width()

        # 현재 폭이 최근 window 봉의 하위 20% 이하이면 1
        width = self.df["bollinger_width"].astype(float)
        threshold = width.rolling(window).quantile(0.2)
        self.df["bollinger_squeeze"] = (width <= threshold).astype(int)
        return self.df

    """
    추세
    """
    def set_efficiency_ratio(self, window=20):
        # close -> efficiency_ratio : 순이동거리 / 총이동거리 (1에 가까우면 추세, 0에 가까우면 횡보)
        close = self.df["close"].astype(float)
        net_move = (close - close.shift(window)).abs()
        total_move = close.diff().abs().rolling(window).sum()
        self.df["efficiency_ratio"] = net_move / total_move.replace(0, np.nan)
        return self.df

    def set_regression_trend(self, window=20):
        # close -> regression_slope, regression_r2 : 회귀선 기울기와 추세의 깔끔함
        close = self.df["close"].astype(float).to_numpy()

        slope = np.full(len(close), np.nan)
        r2 = np.full(len(close), np.nan)

        x = np.arange(window) - (window - 1) / 2       # 평균이 0 인 시간축
        x_square_sum = (x ** 2).sum()

        # window 만큼 잘라서 -> 최소제곱 회귀 -> 마지막 봉 위치에 저장
        for end in range(window - 1, len(close)):
            y = close[end - window + 1 : end + 1]
            y_mean = y.mean()
            y_centered = y - y_mean
            xy_sum = (x * y_centered).sum()
            y_square_sum = (y_centered ** 2).sum()

            # 종목 간 비교를 위해 기울기는 구간 평균가로 나눈다 (봉당 변화율)
            slope[end] = (xy_sum / x_square_sum) / y_mean
            if y_square_sum > 0:
                r2[end] = xy_sum ** 2 / (x_square_sum * y_square_sum)

        self.df["regression_slope"] = slope
        self.df["regression_r2"] = r2
        return self.df

    def set_ema_distance_atr(self, window=20):
        # close, atr -> ema_distance_atr : EMA 이격을 ATR 단위로 환산
        if "atr" not in self.df.columns:
            self.set_atr()

        close = self.df["close"].astype(float)
        ema = close.ewm(span=window, adjust=False).mean()
        atr = self.df["atr"].astype(float).replace(0, np.nan)
        self.df["ema_distance_atr"] = (close - ema) / atr
        return self.df

    """
    가격 위치
    """
    def set_donchian_position(self, window=20):
        # high, low, close -> donchian_position : 최근 고가~저가 범위 안에서의 종가 위치 (0~1)
        highest = self.df["high"].astype(float).rolling(window).max()
        lowest = self.df["low"].astype(float).rolling(window).min()
        close = self.df["close"].astype(float)

        price_range = (highest - lowest).replace(0, np.nan)
        self.df["donchian_position"] = (close - lowest) / price_range
        return self.df

    def set_drawdown_from_high(self, window=100):
        # high, close -> drawdown_from_high : 최근 고점 대비 하락률 (0 이하)
        highest = self.df["high"].astype(float).rolling(window).max()
        self.df["drawdown_from_high"] = self.df["close"].astype(float) / highest - 1
        return self.df

    def set_rolling_vwap_gap(self, window=20):
        # high, low, close, volume -> rolling_vwap_gap : 구간 VWAP 대비 이격률
        close = self.df["close"].astype(float)
        volume = self.df["volume"].astype(float)
        typical = (self.df["high"].astype(float) + self.df["low"].astype(float) + close) / 3

        volume_sum = volume.rolling(window).sum().replace(0, np.nan)
        vwap = (typical * volume).rolling(window).sum() / volume_sum
        self.df["rolling_vwap_gap"] = close / vwap - 1
        return self.df

    """
    거래량 / 유동성
    """
    def set_relative_volume_by_time(self, days=20):
        # datetime, volume -> relative_volume_by_time : 같은 시각의 과거 평균 대비 거래량
        # 1 = 평소 수준. 과거 데이터가 1개만 있어도 계산하므로 앞부분은 표본이 적다
        volume = self.df["volume"].astype(float)

        # 같은 시:분끼리 묶는다 (일봉 이상은 전부 한 묶음 -> 직전 days 봉 평균)
        minute_of_day = self.df["datetime"].dt.hour * 60 + self.df["datetime"].dt.minute

        past_mean = pd.Series(np.nan, index=self.df.index)
        for _, same_time in volume.groupby(minute_of_day):
            # 현재 봉은 평균에서 제외 (shift)
            past_mean.loc[same_time.index] = same_time.shift(1).rolling(days, min_periods=1).mean()

        self.df["relative_volume_by_time"] = volume / past_mean.replace(0, np.nan)
        return self.df

    def set_amihud_illiquidity(self, window=20):
        # close, volume -> amihud_illiquidity : 거래대금 대비 가격 변화 (클수록 유동성 낮음)
        # 단위 : 거래대금 100만(KRW 또는 USDT)당 수익률 절대값. 통화가 다른 거래소끼리는 비교하지 않는다
        close = self.df["close"].astype(float)
        trade_value = (close * self.df["volume"].astype(float)).replace(0, np.nan)

        impact = close.pct_change().abs() / trade_value * 1_000_000
        self.df["amihud_illiquidity"] = impact.rolling(window).mean()
        return self.df

    def set_money_flow_index(self, window=14):
        # high, low, close, volume -> money_flow_index : 거래량을 반영한 RSI (0~100)
        typical = (self.df["high"].astype(float) + self.df["low"].astype(float) + self.df["close"].astype(float)) / 3
        money_flow = typical * self.df["volume"].astype(float)
        change = typical.diff()

        # 대표가 상승 봉 / 하락 봉의 자금 흐름을 나눠서 합산 (첫 봉은 방향이 없어 NaN)
        positive = money_flow.where(change > 0, 0).where(change.notna())
        negative = money_flow.where(change < 0, 0).where(change.notna())
        positive_sum = positive.rolling(window).sum()
        negative_sum = negative.rolling(window).sum()

        total = (positive_sum + negative_sum).replace(0, np.nan)
        self.df["money_flow_index"] = 100 * positive_sum / total
        return self.df

    def set_chaikin_money_flow(self, window=20):
        # high, low, close, volume -> chaikin_money_flow : 매수/매도 압력 (-1~1)
        if "close_location_value" not in self.df.columns:
            self.set_close_location_value()

        volume = self.df["volume"].astype(float)
        flow_sum = (self.df["close_location_value"] * volume).rolling(window).sum()
        volume_sum = volume.rolling(window).sum().replace(0, np.nan)
        self.df["chaikin_money_flow"] = flow_sum / volume_sum
        return self.df

    def set_price_volume_corr(self, window=20):
        # close, volume -> price_volume_corr : 수익률과 거래량 변화의 상관
        price_change = self.df["close"].astype(float).pct_change()

        # 직전 거래량이 0 이면 변화율이 무한대가 되므로 제외
        volume_change = self.df["volume"].astype(float).pct_change().replace([np.inf, -np.inf], np.nan)

        corr = price_change.rolling(window).corr(volume_change)
        self.df["price_volume_corr"] = corr.replace([np.inf, -np.inf], np.nan)
        return self.df

    """
    캔들 형태
    """
    def set_body_range_ratio(self):
        # open, high, low, close -> body_range_ratio : 전체 길이 중 몸통 비율 (0~1)
        body = (self.df["close"].astype(float) - self.df["open"].astype(float)).abs()
        candle_range = self.df["high"].astype(float) - self.df["low"].astype(float)

        ratio = body / candle_range.replace(0, np.nan)
        self.df["body_range_ratio"] = ratio.fillna(0)
        return self.df

    def set_close_location_value(self):
        # high, low, close -> close_location_value : 봉 안에서의 종가 위치 (-1~1)
        high = self.df["high"].astype(float)
        low = self.df["low"].astype(float)
        close = self.df["close"].astype(float)

        location = ((close - low) - (high - close)) / (high - low).replace(0, np.nan)
        self.df["close_location_value"] = location.fillna(0)
        return self.df

    def set_consecutive_candles(self):
        # open, close -> consecutive_candles : 연속 양봉(+) / 음봉(-) 개수
        open_ = self.df["open"].astype(float).to_numpy()
        close = self.df["close"].astype(float).to_numpy()

        counts = np.zeros(len(close), dtype=int)
        count = 0
        for i in range(len(close)):
            if close[i] > open_[i]:
                # 양봉 : 직전도 양봉이면 +1, 아니면 1 부터
                count = count + 1 if count > 0 else 1
            elif close[i] < open_[i]:
                count = count - 1 if count < 0 else -1
            else:
                count = 0
            counts[i] = count

        self.df["consecutive_candles"] = counts
        return self.df

    """
    수익률 분포
    """
    def set_return_skew_kurt(self, window=50):
        # close -> return_skew, return_kurt : 수익률 분포의 치우침과 꼬리 두께
        returns = self.df["close"].astype(float).pct_change()
        self.df["return_skew"] = returns.rolling(window).skew()
        self.df["return_kurt"] = returns.rolling(window).kurt()
        return self.df

    def set_return_autocorr(self, window=50):
        # close -> return_autocorr : 직전 수익률과의 상관 (+ 모멘텀, - 평균회귀)
        returns = self.df["close"].astype(float).pct_change()
        corr = returns.rolling(window).corr(returns.shift(1))
        self.df["return_autocorr"] = corr.replace([np.inf, -np.inf], np.nan)
        return self.df

    """
    지표 조합
    """
    def set_rsi_divergence(self, window=20):
        # close, rsi -> rsi_divergence : 가격과 RSI 방향의 불일치
        #  1 : 상승 다이버전스 (window 봉 전보다 가격은 하락, RSI 는 상승)
        # -1 : 하락 다이버전스 (가격은 상승, RSI 는 하락)
        #  0 : 불일치 없음
        if "rsi" not in self.df.columns:
            self.set_rsi()

        close = self.df["close"].astype(float)
        price_change = close - close.shift(window)
        rsi = self.df["rsi"].astype(float)
        rsi_change = rsi - rsi.shift(window)

        bullish = (price_change < 0) & (rsi_change > 0)
        bearish = (price_change > 0) & (rsi_change < 0)
        self.df["rsi_divergence"] = np.where(bullish, 1, np.where(bearish, -1, 0))
        return self.df
