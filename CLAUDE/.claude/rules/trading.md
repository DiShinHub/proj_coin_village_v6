---
paths:
  - "core-system/apps/background/service/auto_trade/**"
  - "core-system/apps/background/service/messenger/**"
  - "core-system/apps/background/service/system/**"
  - "core-system/apps/background/modules/exchange_*.py"
  - "core-system/apps/background/middlewares/orderbook_handler.py"
  - "core-system/apps/background/decorations/transaction_lock.py"
---

# 매매 시스템 및 데이터 흐름
실거래 안전 수칙은 루트 `CLAUDE.md`의 "반드시 주의 (실거래 시스템)"를 우선한다.

## 매매 데이터 흐름
1. `auto_trade/cv_auto_trade_prod01_gen01` : 업비트 websocket 호가 → Redis (키에 티커·타임스탬프, TTL `ttl_orderbook`)
2. `prod02/prod03` : `OrderbookHandler`가 키를 시간순으로 읽어 티커별 신규 호가마다 `*Core` 객체를 새 프로세스로 실행. 티커 설정은 `service_options.order_intensities`
3. 프로세스 간 상태는 Redis에 저장, 주문 중 중복 방지는 `decorations/transaction_lock.py`
4. 주문은 `modules/exchange_upbit.py` → 결과는 `trade_result` 테이블
5. 알림은 Redis `slack_msg_box`에 적재 → `messenger/cv_messenger_gen01`이 Slack 전송

`system/cv_request_generator_gen01`은 과거 데이터를 큐에 재생하는 용도.

## 매매 관련 주의 (요약)
- `paper_trading` 값이 없으면 실거래다.
- `sell_coin` 인자는 실거래 시 코인 수량, `buy_coin` 인자는 원화 금액.
- `cv_redis_cleaner_gen01`은 매매 상태·호가 큐·메시지 큐를 모두 지운다.
