# 운영 매뉴얼

## 실행 / 빌드 / 중지
`.claude/rules/docker.md` 참고. 스크립트는 컨테이너를 내리므로 요청 없이 실행하지 않는다.

## 코드 반영 시점
- 옵션(`service_options` 등)만 바꾸면 반영되지 않는다. 해당 서비스를 껐다 켠다(`activate_yn`).
- `apps/background`는 볼륨 마운트라 서비스 파일 수정은 껐다 켜면 반영된다. `modules/`, `middlewares/`, `dao/` 등 공용 모듈 수정은 컨테이너 재시작이 필요하다.

## 로그
- 컨테이너 `/apps/logs/<컨테이너명>/`
- 호스트 `core-system/docker-compose/volumes/logs/`

## DB 백업 / 복구
`_ascm/bat/postgres/_readme.md` (미검증 표시 있음)

## 데스크톱
`_ascm/bat/desktop/`의 `*-build.bat`, `*-load.bat`. 각 앱은 자체 `venv/`, `requirements.txt`, `.env`를 쓴다(`cv-start.bat`의 데스크톱 구동 부분은 주석 처리됨).
