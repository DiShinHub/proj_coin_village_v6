# 상세 아키텍처

## 저장소 구성
`proj_coin_village_v6/`는 git 저장소 1개(브랜치 `master`)다.

| 폴더 | 역할 | 스택 |
|---|---|---|
| `core-system/apps/background/` | 핵심. DB 설정을 보고 서비스를 프로세스로 띄우는 백그라운드 앱 | Python 3.10.9 (Docker), Poetry |
| `core-system/apps/api/` | 비어 있음 (예정) | |
| `core-system/docker-compose/`, `docker/` | 컨테이너 정의. 환경파일은 `docker-compose/env/.env` | Docker Compose |
| `core-system/labs/` | Jupyter 실험 노트북 (운영 코드 아님) | |
| `desktop/pc-gui/` | 서비스 on/off·등록·수정용 데스크톱 GUI | Python Eel + HTML/JS, PyInstaller |
| `desktop/webbot/` | 브라우저 창 배치/순환 봇 | Flask(포트 20000) + Selenium |
| `_ascm/bat`, `_ascm/sh` | 빌드/실행/DB 백업 스크립트 | |

## background 앱 (core-system/apps/background)
import 경로는 `background.*` (`PYTHONPATH=/apps`).

### 폴더별 역할
| 폴더 | 내용 |
|---|---|
| `service/` | 실제 서비스 (규칙은 `.claude/rules/service.md`) |
| `middlewares/` | 프로세스/서비스/호가/AutoML 핸들러 |
| `modules/` | 외부 연동: 거래소(upbit, binance, kis), postgres, redis, minio, slack, openai, log |
| `dao/` | SQL (psycopg2, f-string으로 조립) — `docs/database.md` |
| `decorations/` | 락, 재시도, 캐시 |
| `config/config.py` | 모든 외부 클라이언트를 환경변수로 생성 |
| `auto_ml/experiments/<이름>/<버전>/` | `derived/preprocess/train/metric/predict.py`를 `AutoMlHandler`가 파일 경로로 로드, MLflow에 기록 |

### 서비스 구동 흐름
1. `main.sh` → `main.py` → `middlewares/process_handler.py`의 `ProcessHandler`
2. 1초마다 `runnable_services` 테이블 조회 (`activate_yn='Y'`, `delete_yn='N'`, `)
3. `execution_path`(모듈 경로)·`execution_class`·`execution_method`를 동적 import 해서 `multiprocessing.Process`로 실행. 목록에서 빠진 `seq`는 종료
4. 생성자 인자는 `seq, service_options, interval_options, schedule_options` 순서의 **위치 인자**이며 값이 `None`인 항목은 빠진다(뒤 인자가 앞으로 밀림)
5. `execution_method`는 `middlewares/service_handler.py`의 실행 방식: `run`(1회 실행 후 `activate_yn='N'`), `interval`(`interval_term`초 반복), `schedule`(cron), `socket`(상시 연결). 서비스는 `main()`을 override 한다

### 매매 데이터 흐름
`.claude/rules/trading.md` 참고.
