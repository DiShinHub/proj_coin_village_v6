# CLAUDE.md
This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 작업원칙
git의 경우 pull 명령 외 아무것도 실행하지 않습니다. 작업자가 보고 판단 후 커밋/푸시합니다.
작업명령이 있지 않은경우 수정안을 먼저 제안 후 수정합니다.
최소한의 수정원칙을 적용합니다. 코드규칙이나 컨벤션을 지키기보단 수정보단 안정적 수정을 지향합니다. 
페어프로그래밍의 원칙을 고수합니다. 
리스트 컴프리헨션이나, 람다식은 지양합니다. 가시성을 높히기 위해 for문이나 언어 특화 문법이 아닌, 공용 언어 문법(for, while 등)을 지향합니다.
작업 후 담당자가 데이터 흐름을 이해할 수 있게 주석을 남겨주세요,주석은 확인 후 수정하거나 삭제 예정입니다.

## 반드시 주의 (실거래 시스템)
- `service/auto_trade/`와 `modules/exchange_*.py`는 실제 계좌로 주문을 낼 수 있다. 검증 목적으로 서비스나 주문 함수를 직접 실행하지 않는다.
- `paper_trading`은 `service_options`에서 읽는다(`cv_auto_trade_prod02_gen02`). **값이 없으면 실거래**다. `prod02_gen01`은 코드에서 `True`로 고정.
- `ExChangeUpbit.sell_coin(krw_order)`는 이름과 달리 실거래 시 인자를 코인 **수량**으로 `sell_market_order`에 넘긴다. `buy_coin`의 인자는 원화 금액이다.
- `_ascm/bat/cv-start.bat`, `cv-build.bat`, `cv-stop.bat`은 컨테이너를 내린다(start/build는 `git pull`도 실행). 요청 없이 실행하지 않는다.
- `cv_redis_cleaner_gen01`은 `flushdb`로 Redis 전체(매매 상태, 호가 큐, 메시지 큐)를 지운다.
- `.env` 값(거래소·Slack·OpenAI 키 등)은 출력하거나 코드·문서에 옮기지 않는다. 필요하면 키 이름만 언급한다.

## 저장소 구성
`proj_coin_village_v6/`는 git 저장소 1개(브랜치 `master`)다. 업비트 중심의 코인 자동매매/리서치 시스템.

| 폴더 | 역할 | 스택 |
|---|---|---|
| `core-system/apps/background/` | 핵심. DB 설정을 보고 서비스를 프로세스로 띄우는 백그라운드 앱 | Python 3.10.9 (Docker), Poetry |
| `core-system/apps/api/` | 비어 있음 (예정) | |
| `core-system/docker-compose/`, `docker/` | 컨테이너 정의. 환경파일은 `docker-compose/env/.env` | Docker Compose |
| `core-system/labs/` | Jupyter 실험 노트북 (운영 코드 아님) | |
| `desktop/pc-gui/` | 서비스 on/off·등록·수정용 데스크톱 GUI | Python Eel + HTML/JS, PyInstaller |
| `desktop/webbot/` | 브라우저 창 배치/순환 봇 | Flask(포트 20000) + Selenium |
| `_ascm/bat`, `_ascm/sh` | 빌드/실행/DB 백업 스크립트 | |

## 실행

### Docker (core-system)
스크립트는 상대경로(`cd ../../../`)를 쓰므로 **해당 스크립트가 있는 폴더에서** 실행한다. 프로젝트명은 `cv-project`.

- `_ascm/bat/cv-start.bat` : git pull → Docker 확인 → `down` 후 `up -d`
- `_ascm/bat/cv-build.bat` : git pull → `down` 후 `build --no-cache`
- `_ascm/bat/cv-stop.bat` : `down`
- 개별 실행: `_ascm/bat/core-system/`, 리눅스는 `_ascm/sh/core-system/`

컨테이너: background 앱, jupyter, postgres(호스트 15432), redis, minio, mlflow.

### 데스크톱
`_ascm/bat/desktop/`의 `*-build.bat`, `*-load.bat`. 각 앱은 자체 `venv/`, `requirements.txt`, `.env`를 쓴다(`cv-start.bat`의 데스크톱 구동 부분은 주석 처리됨).

### 패키지 추가
`core-system/pyproject.toml` 수정 → `poetry lock` → 이미지 재빌드. 그룹 `cpu`, `api`, `jupyter`는 background 이미지에서 제외된다.

### 테스트 / 린트
자동화된 테스트, 린트 설정은 없다. 검증하지 못한 부분은 그대로 보고한다.

### 로그 / DB
- 로그: 컨테이너 `/apps/logs/<컨테이너명>/`, 호스트 `core-system/docker-compose/volumes/logs/`
- DB 백업/복구: `_ascm/bat/postgres/_readme.md` (미검증 표시 있음)
- 테이블 DDL은 저장소에 없다. 스키마는 DAO의 쿼리를 보거나 작업자에게 확인한다.

## 아키텍처 (core-system/apps/background)
import 경로는 `background.*` (`PYTHONPATH=/apps`).

### 서비스 구동 흐름
1. `main.sh` → `main.py` → `middlewares/process_handler.py`의 `ProcessHandler`
2. 1초마다 `runnable_services` 테이블 조회 (`activate_yn='Y'`, `delete_yn='N'`, `activate_on='background'`)
3. `execution_path`(모듈 경로)·`execution_class`·`execution_method`를 동적 import 해서 `multiprocessing.Process`로 실행. 목록에서 빠진 `seq`는 종료
4. 생성자 인자는 `seq, service_options, interval_options, schedule_options` 순서의 **위치 인자**이며 값이 `None`인 항목은 빠진다(뒤 인자가 앞으로 밀림)
5. `execution_method`는 `middlewares/service_handler.py`의 실행 방식: `run`(1회 실행 후 `activate_yn='N'`), `interval`(`interval_term`초 반복), `schedule`(cron), `socket`(상시 연결). 서비스는 `main()`을 override 한다

### 코드 반영 시점
- 옵션(`service_options` 등)만 바꾸면 반영되지 않는다. 해당 서비스를 껐다 켠다(`activate_yn`).
- `apps/background`는 볼륨 마운트라 서비스 파일 수정은 껐다 켜면 반영된다. `modules/`, `middlewares/`, `dao/` 등 공용 모듈 수정은 컨테이너 재시작이 필요하다.

### 매매 데이터 흐름
1. `auto_trade/cv_auto_trade_prod01_gen01` : 업비트 websocket 호가 → Redis (키에 티커·타임스탬프, TTL `ttl_orderbook`)
2. `prod02/prod03` : `OrderbookHandler`가 키를 시간순으로 읽어 티커별 신규 호가마다 `*Core` 객체를 새 프로세스로 실행. 티커 설정은 `service_options.order_intensities`
3. 프로세스 간 상태는 Redis에 저장, 주문 중 중복 방지는 `decorations/transaction_lock.py`
4. 주문은 `modules/exchange_upbit.py` → 결과는 `trade_result` 테이블
5. 알림은 Redis `slack_msg_box`에 적재 → `messenger/cv_messenger_gen01`이 Slack 전송

`system/cv_request_generator_gen01`은 과거 데이터를 큐에 재생하는 용도.

### 폴더별 역할
| 폴더 | 내용 |
|---|---|
| `service/` | 실제 서비스: `auto_trade`, `data_collector`, `research`, `visualizer`, `messenger`, `system`, `test` |
| `middlewares/` | 프로세스/서비스/호가/AutoML 핸들러 |
| `modules/` | 외부 연동: 거래소(upbit, binance, kis), postgres, redis, minio, slack, openai, log |
| `dao/` | SQL (psycopg2, f-string으로 조립) |
| `decorations/` | 락, 재시도, 캐시 |
| `config/config.py` | 모든 외부 클라이언트를 환경변수로 생성 |
| `auto_ml/experiments/<이름>/<버전>/` | `derived/preprocess/train/metric/predict.py`를 `AutoMlHandler`가 파일 경로로 로드, MLflow에 기록 |

환경변수를 추가하면 `.env`, `docker-compose.yml`의 `environment`(필요 시 jupyter도), `config/config.py`를 함께 맞춘다.

### 서비스 추가 방법
`service/<분류>/cv_<이름>_genNN.py`에 `ServiceHandler` 상속 클래스를 만들고 `runnable_services`에 등록한다. 기존 서비스를 크게 바꿀 때는 새 `gen` 파일을 만드는 방식을 따른다.
