---
paths:
  - "core-system/apps/background/service/**"
---

# 서비스 개발 규칙
서비스 소스: `core-system\apps\background\service`

## 1. 기본 설계 원칙
core-system\apps\background\service 하위에 정의된다.
하나의 Service를 독립적인 Service pack으로 간주한다.
각 Service는 독립적인 비즈니스 로직을 수행하는 최소 실행 단위이다.
Service 간 의존성을 최소화하고, 각자의 책임과 역할을 명확하게 분리한다.
디렉터리 구조는 1 Depth 체제를 유지한다.
모든 Service는 ServiceHandler를 기본 클래스로 상속한다.

## 2. 디렉터리 및 파일명 규칙
Service 파일은 별도의 하위 디렉터리를 생성하지 않고, 동일한 Service 디렉터리 내에 배치한다.
파일명 규칙
cv_{name}_gen_{n}.py
cv: Service의 공통 Prefix
첫 번째 {name}: Service 이름
gen: Generation 구분자
두 번째 {n}: Generation 번호

**예시**
```
service/
├── cv_llm_reporter__massive_economy_gen01.py
├── cv_llm_reporter__massive_geopolitic_gen01.py
├── cv_redis_flusher_gen01.py
├── cv_redis_messenger_gen01.py
├── cv_tester_gen01.py
```

## 3. 클래스명 규칙
파일명과 동일한 식별 체계를 CamelCase로 변환하여 클래스명을 정의한다.
클래스명 규칙
CV{Service이름}Gen{Generation번호}

**예시**
파일명/클래스명
cv_llm_reporter__massive_economy_gen01.py/CVLlmReporterMassiveEconomyGen01
cv_llm_reporter__geopolitic_economy_gen01.py/CVLlmReporterMassiveGeopoliticGen01

모든 클래스는 ServiceHandler를 상속해야 한다.

## 4. 클래스 구성 규칙
각 Service 클래스는 다음 구조를 기본으로 한다.

### 4.1. Description
클래스 상단 Docstring에 해당 Service의 목적과 비즈니스 로직을 기술한다.
필수 기재 항목:
Service Name: 서비스명
Generation: Generation 번호
Desc: 서비스의 목적 및 주요 비즈니스 로직
Description은 단순한 기술 구현 설명이 아니라, 해당 Service가 수행하는 비즈니스 작업을 중심으로 작성한다.

### 4.2. Main
모든 Service의 진입점(Entry Point)은 main() 메서드로 통일한다.
실제 비즈니스 로직은 main()에서 시작한다.
예외 처리를 기본적으로 포함한다.
예외 발생 시 Logger를 통해 클래스명과 오류 내용을 기록한다.

## 5. 기본 코드 템플릿
```python
class CVTesterGen1(ServiceHandler):
    """
    Service Name : CVTester
    Generation : 1

    Desc :
    - 테스터
    """

    def main(self):
        try:
            # Business Logic
            {비즈니스 로직 정의}

        except Exception as e:
            self.log.info(
                f"class : {self.__class__.__name__}, error : {str(e)}"
            )
```

## 6. 핵심 준수 사항
Service는 하나의 독립적인 Service pack으로 설계한다.
디렉터리 구조는 1 Depth를 유지한다.
파일명은 cv_{name}_gen_{n}.py 규칙을 따른다.
클래스명은 CV{name}Gen{n} 규칙을 따른다.
모든 클래스는 ServiceHandler를 상속한다.
비즈니스 목적과 처리 내용을 Docstring에 명시한다.
모든 Service의 진입점은 main()으로 통일한다.
예외 처리를 포함하고 Logger를 통해 오류를 기록한다.

## 서비스 추가 방법
`service/cv_{name}_gen_{n}.py`에 `ServiceHandler` 상속 클래스를 만들고 PostgreSQL `runnable_services`에 등록한다. 
기존 서비스를 크게 바꿀 때는 새 `gen` 파일을 만드는 방식을 따른다.
등록 컬럼과 실행 방식(`run`/`interval`/`schedule`/`socket`)은 `docs/architecture.md`의 "서비스 구동 흐름"을 참고한다.
