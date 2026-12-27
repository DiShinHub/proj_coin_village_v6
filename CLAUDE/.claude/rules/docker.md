---
paths:
  - "core-system/docker-compose/**"
  - "core-system/docker/**"
  - "core-system/pyproject.toml"
  - "core-system/apps/background/config/**"
  - "_ascm/**"
---

# Docker 운영 및 배포

## 실행 (core-system)
스크립트는 상대경로(`cd ../../../`)를 쓰므로 **해당 스크립트가 있는 폴더에서** 실행한다. 프로젝트명은 `cv-project`.
- `_ascm/bat/cv-start.bat` : git pull → Docker 확인 → `down` 후 `up -d`
- `_ascm/bat/cv-build.bat` : git pull → `down` 후 `build --no-cache`
- `_ascm/bat/cv-stop.bat` : `down`
- 개별 실행: `_ascm/bat/core-system/`, 리눅스는 `_ascm/sh/core-system/`

위 스크립트는 컨테이너를 내리므로 요청 없이 실행하지 않는다.

컨테이너: background 앱, jupyter, postgres, redis, minio, mlflow.
환경요소는 core-system\docker-compose\env의 .env를 참고하라. (값은 출력하지 않고 키 이름만 언급한다)

## 환경변수 추가
환경변수를 추가하면 `.env`, `docker-compose.yml`의 `environment`(필요 시 jupyter도), `config/config.py`를 함께 맞춘다.

## 패키지 추가
`core-system/pyproject.toml` 수정 → `poetry lock` → 이미지 재빌드. 그룹 `cpu`, `api`, `jupyter`는 background 이미지에서 제외된다.

## 코드 반영 시점
`docs/operations.md`의 "코드 반영 시점"을 참고한다.
