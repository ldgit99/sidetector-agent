# 교육공학 SCIE/SSCI 스페셜 이슈 알림 하네스 구현 계획

## 1. 목적

이 프로젝트의 목표는 교육공학 중심 SCIE/SSCI급 저널에서 올라오는 스페셜 이슈 또는 Call for Papers 공고를 공식 채널에서 탐지하고, 사람이 바로 검토할 수 있는 이메일 초안으로 정리하는 감시 하네스를 구축하는 것이다.

이 시스템은 다음 원칙을 따른다.

- 1차 소스는 공식 저널 페이지와 공식 출판사 페이지로 한정한다.
- 특집호 공고 탐지와 저널 색인 자격 검증은 분리한다.
- 초기 운영은 하루 1회 배치 실행을 기본값으로 둔다.
- 결과물은 자동 발송이 아니라 `outbox/email_draft.md` 형태의 이메일 초안이다.

## 2. 구현 범위

### 포함 범위

- 교육공학 중심 seed 저널 목록 관리
- 공식 페이지 기반 공고 탐지
- 신규 항목 dedupe
- SCIE/SSCI 자격 보조 검증
- findings 누적 저장
- 이메일 초안 생성
- 하네스용 에이전트와 스킬 정의

### 제외 범위

- 즉시 메일 발송 자동화
- Slack/Teams/웹훅 실시간 전송
- 교육학 전 분야 전체 확장
- 비공식 소스 수집
- 완전 자동 SCIE/SSCI 확정 판정

## 3. 현재 산출물

현재 저장소에는 아래 기초 자산이 준비되어 있다.

- 연구 문서: `research.md`
- 에이전트 정의: `.claude/agents/*.md`
- 모니터링 스킬: `.claude/skills/education-special-issue-monitor/`
- 오케스트레이터 스킬: `.claude/skills/education-special-issue-orchestrator/`
- seed 설정: `config/journals.yml`
- 데이터 저장소:
  - `data/seen_items.json`
  - `data/findings.jsonl`
  - `outbox/email_draft.md`

다음 단계는 이 문서 기반 골격 위에 실제 실행 로직을 붙이는 것이다.

## 4. 목표 아키텍처

시스템은 크게 네 계층으로 나눈다.

### 4.1 Seed and Source Layer

- 저널 seed를 `config/journals.yml`에서 관리한다.
- 각 저널은 다음 메타데이터를 가진다.
  - `journal_title`
  - `publisher`
  - `official_url`
  - `monitoring_urls`
  - `publisher_patterns`
  - `priority`
  - `monitoring_mode`
  - `index_status`
  - `index_evidence`
  - `notes`

### 4.2 Monitoring Layer

- seed 저널의 공식 페이지를 순회한다.
- 공고 후보를 키워드와 문맥 기준으로 추출한다.
- 과거 완료 호와 현재 모집 공고를 구분한다.

### 4.3 Verification Layer

- 각 발견 항목이 속한 저널의 색인 자격을 보수적으로 판정한다.
- 직접 근거가 부족하면 `needs_review`를 유지한다.
- findings에는 확정값과 근거를 함께 기록한다.

### 4.4 Digest Layer

- 신규 발견만 이메일 초안에 포함한다.
- 근거 부족, 날짜 미확정, 구조 파싱 애매한 항목은 `검토 필요` 섹션으로 이동한다.

## 5. 데이터 계약

### 5.1 Seed 파일

파일: `config/journals.yml`

역할:

- 추적 대상 저널 목록의 단일 출처
- 초기 우선순위와 상태값 보관
- 출판사별 모니터링 패턴 지정

상태값:

- `active`: 즉시 감시
- `review_first`: 구조 검토 후 감시
- `paused`: 임시 비활성

### 5.2 Dedupe 저장소

파일: `data/seen_items.json`

역할:

- 이전 실행에서 본 공고의 식별자를 기록한다.
- 신규 여부 판정에 사용한다.

우선순위:

1. DOI가 있으면 `doi:{value}`
2. 없으면 `url_title:{source_url}::{normalized_title}`

### 5.3 Findings 저장소

파일: `data/findings.jsonl`

각 줄은 하나의 공고 레코드로 저장한다.

표준 필드:

- `journal_title`
- `publisher`
- `index_status`
- `source_url`
- `announcement_type`
- `announcement_title`
- `deadline`
- `guest_editors`
- `published_date`
- `matched_keywords`
- `confidence`
- `notes`

추가 권장 필드:

- `dedupe_key`
- `index_evidence`
- `discovered_at`
- `run_id`
- `status`

### 5.4 Email 초안

파일: `outbox/email_draft.md`

구조:

1. 실행 시각
2. 신규 발견
3. 검토 필요
4. 운영 메모

## 6. 에이전트 책임 분리

### `source-scout`

- seed 목록 품질 관리
- 공식 URL 검토
- 출판사별 관찰 포인트 갱신

### `call-monitor`

- 공식 페이지 순회
- 공고 후보 추출
- 표준 findings 레코드 작성

### `index-verifier`

- 저널 색인 자격 검토
- `index_status`와 `index_evidence` 부착
- `needs_review` 판정 유지

### `digest-writer`

- 신규 항목만 이메일 초안으로 요약
- 불확실 항목을 별도 섹션으로 분리

### `qa-reviewer`

- dedupe, 링크, 날짜, 필수 필드, 자격 근거 검수

### `orchestrator`

- 실행 순서 제어
- 부분 실패 시 1회 재시도
- 누락을 기록하고 부분 완료 허용

## 7. 구현 단계

### Phase 1. 실행 엔진 골격

목표:

- 실제 파일을 읽고 쓰는 최소 실행 루프를 만든다.

작업:

- `scripts/` 또는 `src/` 아래에 배치 실행 진입점 추가
- 실행 인자 정의
  - 전체 실행
  - 특정 저널만 실행
  - dry-run
- 실행 시 `run_id` 생성
- 로그 디렉토리 또는 `_workspace/` 산출물 경로 정의

완료 기준:

- 빈 실행이라도 `run_id`와 실행 요약을 남긴다.
- 기존 파일 구조를 읽고 결과 파일을 갱신할 수 있다.

### Phase 2. Seed 로더와 상태 저장소 구현

목표:

- `config/journals.yml`, `data/seen_items.json`, `data/findings.jsonl`를 안정적으로 다룬다.

작업:

- YAML 로더 구현
- JSON 상태 읽기/쓰기 구현
- JSONL append 유틸 추가
- 필수 필드 검증

완료 기준:

- seed 파일을 읽어 active/review_first/paused를 분리할 수 있다.
- findings를 append하고 seen 상태를 보존할 수 있다.

### Phase 3. 출판사별 수집기 구현

목표:

- Springer Nature와 Taylor & Francis에서 실제 공고 후보를 추출할 수 있게 한다.

작업:

- Springer 파서 구현
  - aims and scope
  - journal updates
  - call for papers
- Taylor & Francis 파서 구현
  - about-this-journal
  - news/offers/calls for papers
- Wiley는 초기에는 `review_first` 기준으로 구조 점검용 수집기만 둔다.

완료 기준:

- 공식 페이지 3개 이상에서 후보를 추출할 수 있다.
- 공고가 없는 페이지에서 오탐을 최소화한다.

### Phase 4. 후보 정규화와 dedupe 구현

목표:

- 추출 결과를 표준 findings 레코드로 통일하고 중복을 제거한다.

작업:

- title 정규화 함수 구현
- dedupe 키 생성 함수 구현
- DOI 우선 판정 로직 구현
- 동일 공고의 재실행 중복 방지 구현

완료 기준:

- 같은 공고를 두 번 돌려도 `seen_items` 기준으로 신규 항목이 다시 생성되지 않는다.

### Phase 5. 색인 검증 로직 구현

목표:

- findings에 보수적인 `index_status`를 붙인다.

작업:

- seed whitelist 우선 검증
- 직접 근거가 있는 항목은 `SCIE`, `SSCI`, `SCIE|SSCI` 기록
- 근거가 약하면 `needs_review`
- `index_evidence` 문자열 또는 구조 추가

완료 기준:

- seed 저널별 `index_status`가 채워진다.
- 직접 판정 불가 항목은 확정하지 않고 `needs_review`로 남는다.

### Phase 6. 이메일 초안 생성기 구현

목표:

- 사람이 바로 검토할 수 있는 이메일 초안을 자동 생성한다.

작업:

- 신규 발견만 포함하는 템플릿 작성
- `검토 필요` 섹션 분리
- 0건 실행 템플릿 구현
- 날짜, 링크, 근거 요약 포맷 통일

완료 기준:

- 신규 항목 0건이면 빈 문서 대신 0건 보고 초안이 생성된다.
- 신규 항목이 있으면 핵심 필드가 빠지지 않는다.

### Phase 7. QA와 회귀 검증

목표:

- 결과물 품질을 자동화 가능한 범위까지 끌어올린다.

작업:

- findings 필수 필드 검사
- 링크 형식 검사
- dedupe 회귀 테스트
- 날짜 파싱 실패 시 notes 대체 확인
- email 초안 구조 검증

완료 기준:

- 핵심 회귀 케이스가 반복 실행에서 안정적으로 통과한다.

## 8. 초기 우선 저널

### 즉시 활성화

1. Educational Technology Research and Development
2. Technology, Pedagogy and Education

### 구조 검토 후 활성화

1. British Journal of Educational Technology
2. Journal of Computer Assisted Learning

운영 원칙:

- v1에서는 active 저널을 소수로 유지한다.
- Wiley는 파서가 안정화되기 전까지 `review_first`를 유지한다.

## 9. 탐지 규칙

### 핵심 키워드

- `call for papers`
- `special issue`
- `special section`
- `themed issue`
- `guest editor`

### 판정 원칙

- 키워드 일치만으로 확정하지 않는다.
- 과거 특집호 소개와 현재 모집 공고를 구분한다.
- guest editor 표기는 강한 신호로 간주한다.
- 마감일이 파싱되지 않으면 notes에 원문을 남긴다.

## 10. 테스트 계획

### 문서 및 설정 검증

- `research.md`의 핵심 주장과 공식 링크가 일치하는지 확인
- `config/journals.yml` 필수 필드 누락 여부 확인

### 수집 테스트

- 실제 CFP가 있는 공식 페이지 3개 이상에서 추출 성공
- 공고가 없는 페이지 3개 이상에서 오탐이 없는지 확인

### dedupe 테스트

- 동일 페이지 재실행 시 중복 신규 항목이 생기지 않는지 확인
- DOI 있는 케이스와 없는 케이스를 각각 검증

### 색인 검증 테스트

- seed 저널의 `index_status`가 비지 않는지 확인
- 직접 판정 불가 항목이 `needs_review`로 남는지 확인

### 이메일 초안 테스트

- 신규 0건 시 요약만 있는 초안 생성
- 신규 1건 이상 시 저널명, 공고명, 링크, 마감일, 근거 포함

## 11. 운영 정책

### 배치 주기

- 기본: 하루 1회
- 필요 시 수동 실행 가능

### 실패 정책

- 페이지 접근 또는 파싱 실패 시 1회 재시도
- 재실패 시 누락 메모를 남기고 전체 실행은 계속

### 확장 정책

- 출판사 구조가 안정화되면 seed를 추가한다.
- 실시간 알림, 메일 발송, 웹 UI는 2단계 이후 범위로 둔다.

## 12. 리스크와 대응

### 리스크 1. 저널별 페이지 구조 편차

대응:

- publisher 패턴과 journal override를 함께 유지한다.

### 리스크 2. 색인 자격 자동 판정의 한계

대응:

- 확정 판정과 `needs_review`를 분리한다.

### 리스크 3. 특집호가 article 페이지가 아닌 소개 페이지에만 있는 경우

대응:

- issue/article 외에 about, updates, calls 허브를 함께 모니터링한다.

### 리스크 4. Wiley 계열 구조 변동

대응:

- 초기에는 `review_first` 상태로 유지하고 파서 안정화 후 활성화한다.

## 13. 완료 기준

다음 조건을 만족하면 v1 완료로 본다.

1. active seed 저널을 하루 1회 순회할 수 있다.
2. 신규 공고를 findings에 표준 구조로 기록할 수 있다.
3. 중복 실행 시 기존 공고를 다시 신규로 만들지 않는다.
4. 각 항목에 `index_status`가 채워진다.
5. 이메일 초안이 `outbox/email_draft.md`에 생성된다.
6. 불확실 항목은 `검토 필요` 섹션으로 분리된다.

## 14. 깃허브 공개 전 정리 체크리스트

- `research.md`와 `plan.md`가 서로 모순되지 않는지 확인
- 예시 데이터에 민감 정보가 없는지 확인
- `config/journals.yml` 링크가 모두 공식 URL인지 확인
- `.claude` 하네스 파일 설명이 과도하게 내부 문맥에 의존하지 않는지 확인
- 실행 로직이 추가되면 사용법을 README 또는 별도 문서로 보강

## 15. 다음 구현 우선순위

가장 먼저 할 일은 아래 순서가 적절하다.

1. 실행 엔진 골격 작성
2. seed/state 로더 작성
3. Springer 수집기 구현
4. Taylor & Francis 수집기 구현
5. dedupe 및 findings 저장
6. index 검증과 이메일 초안 생성
7. QA 테스트 추가

이 순서를 따르면 가장 안정적인 출판사부터 작동시키면서 전체 파이프라인을 빠르게 검증할 수 있다.
