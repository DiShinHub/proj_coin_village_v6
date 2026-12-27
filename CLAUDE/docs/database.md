# DAO 및 DB 구조

## 저장소
| 저장소 | 용도 |
|---|---|
| PostgreSQL | 서비스 등록(`runnable_services`), 매매 결과(`trade_result`), 리서치 데이터 등 |
| Redis | 호가 큐(TTL `ttl_orderbook`), 프로세스 간 매매 상태, Slack 메시지 큐(`slack_msg_box`) |
| MinIO / MLflow | AutoML 산출물 및 실험 기록 |

## DAO
- 위치: `core-system/apps/background/dao/`
- psycopg2 사용, SQL은 f-string으로 조립한다.

## 스키마
- 테이블 DDL은 저장소에 없다. 스키마는 DAO의 쿼리를 보거나 작업자에게 확인한다.

## 주요 테이블
### runnable_services
서비스 등록/구동 테이블. `ProcessHandler`가 1초마다 조회한다.
- 조회 조건: `activate_yn='Y'`, `delete_yn='N'`,`
- 실행 정보: `seq`, `execution_path`, `execution_class`, `execution_method`
- 옵션: `service_options`, `interval_options`(`interval_term`), `schedule_options`
- `run` 방식은 1회 실행 후 `activate_yn='N'`으로 바뀐다.

### trade_result
`modules/exchange_upbit.py`를 통한 주문 결과가 적재된다.

## 백업 / 복구
`_ascm/bat/postgres/_readme.md` (미검증 표시 있음)
