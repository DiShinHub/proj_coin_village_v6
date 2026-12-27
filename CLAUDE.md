# CLAUDE.md
This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 프로젝트 개요
주식/코인 자동매매/리서치 시스템.
`proj_coin_village_v6/`는 git 저장소 1개(브랜치 `master`)다. Docker 프로젝트명은 `cv-project`.

## 아키텍처 요약
| 폴더 | 역할 |
|---|---|
| `core-system/apps/background/` | 핵심. DB(`runnable_services`) 설정을 보고 서비스를 프로세스로 띄우는 백그라운드 앱 |
| `core-system/docker-compose/`, `docker/` | 컨테이너 정의. 환경파일은 `docker-compose/env/.env` |
| `desktop/pc-gui/`, `desktop/webbot/` | 서비스 관리 GUI, 브라우저 봇 |
| `_ascm/bat`, `_ascm/sh` | 빌드/실행/DB 백업 스크립트 |

흐름: `ProcessHandler`가 1초마다 `runnable_services` 조회 → 서비스 클래스 동적 import → `multiprocessing.Process`로 실행.

## 상세 문서
| 파일 | 내용 | 로딩 |
|---|---|---|
| `CLAUDE/.claude/rules/service.md` | 서비스 개발 규칙 (파일명·클래스명·템플릿) | `service/` 작업 시 자동 |
| `CLAUDE/.claude/rules/trading.md` | 매매 시스템 및 데이터 흐름 | 매매 관련 파일 작업 시 자동 |
| `CLAUDE/.claude/rules/docker.md` | Docker 운영 및 배포 | 컨테이너·환경변수 작업 시 자동 |
| `CLAUDE/.claude/rules/coding.md` | 코딩 스타일 및 개발 원칙 | 항상 |
| `CLAUDE/docs/architecture.md` | 상세 아키텍처, 폴더별 역할, 서비스 구동 흐름 | 필요 시 읽는다 |
| `CLAUDE/docs/database.md` | DAO 및 DB 구조 | DB·DAO 작업 시 읽는다 |
| `CLAUDE/docs/operations.md` | 운영 매뉴얼 (반영 시점, 로그, 백업, 데스크톱) | 운영 작업 시 읽는다 |

## 반드시 주의 (실거래 시스템)
- `service/auto_trade/`와 `modules/exchange_*.py`는 실제 계좌로 주문을 낼 수 있다. 검증 목적으로 서비스나 주문 함수를 직접 실행하지 않는다.
- `paper_trading`은 `service_options`에서 읽는다(`cv_auto_trade_prod02_gen02`). **값이 없으면 실거래**다. `prod02_gen01`은 코드에서 `True`로 고정.
- `ExChangeUpbit.sell_coin(krw_order)`는 이름과 달리 실거래 시 인자를 코인 **수량**으로 `sell_market_order`에 넘긴다. `buy_coin`의 인자는 원화 금액이다.
- `_ascm/bat/cv-start.bat`, `cv-build.bat`, `cv-stop.bat`은 컨테이너를 내린다(start/build는 `git pull`도 실행). 요청 없이 실행하지 않는다.
- `cv_redis_cleaner_gen01`은 `flushdb`로 Redis 전체(매매 상태, 호가 큐, 메시지 큐)를 지운다.
- `.env` 값(거래소·Slack·OpenAI 키 등)은 출력하거나 코드·문서에 옮기지 않는다. 필요하면 키 이름만 언급한다.

## 작업원칙
git의 경우 pull 명령 외 아무것도 실행하지 않습니다. 작업자가 보고 판단 후 커밋/푸시합니다.
페어프로그래밍의 원칙을 고수합니다.
코딩 스타일(리스트 컴프리헨션·람다 지양, 데이터 흐름 주석)은 `.claude/rules/coding.md`를 따릅니다.

## 수정원칙
작업원칙을 기본적으로 따릅니다.
작업명령이 있지 않은경우 수정안을 먼저 제안 후 수정합니다.
최소한의 수정원칙을 적용합니다.
