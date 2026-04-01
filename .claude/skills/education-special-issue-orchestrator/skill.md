---
name: education-special-issue-orchestrator
description: "교육공학 SCIE/SSCI 저널의 특집호 공고 감시 에이전트 팀을 조율하는 오케스트레이터. seed 저널 점검, 공식 페이지 감시, index 검증, findings 누적, 이메일 초안 생성까지 한 번에 수행할 때 반드시 이 스킬을 사용할 것."
---

# Education Special Issue Orchestrator

교육공학 특집호 감시 에이전트 팀을 조율하여 최신 이메일 초안을 생성하라.

## 실행 모드: 에이전트 팀

## 에이전트 구성

| 팀원 | 에이전트 타입 | 역할 | 스킬 | 출력 |
|---|---|---|---|---|
| source-scout | source-scout | 공식 소스와 seed 관리 | education-special-issue-monitor | `config/journals.yml` 검토 메모 |
| call-monitor | call-monitor | 공고 후보 추출 | education-special-issue-monitor | `data/findings.jsonl` 후보 |
| index-verifier | index-verifier | 색인 자격 검증 | education-special-issue-monitor | findings 보강 |
| digest-writer | digest-writer | 이메일 초안 작성 | 직접 작성 | `outbox/email_draft.md` |
| qa-reviewer | qa-reviewer | dedupe/링크/형식 QA | 직접 검수 | QA 메모 |

## 워크플로우

### Phase 1: 준비

1. 사용자 요청과 실행 범위를 읽는다.
2. `config/journals.yml`, `data/seen_items.json`, `data/findings.jsonl`, `outbox/email_draft.md` 경로를 확인한다.
3. `_workspace/`가 있으면 이번 실행 메모를 남기고 없으면 생성한다.

### Phase 2: 팀 구성

1. 팀을 생성한다.
2. 다음 작업을 등록한다.
   - source-scout: seed와 monitoring URL 검토
   - call-monitor: active seed 순회 및 공고 후보 추출
   - index-verifier: 발견 저널의 index 근거 부착
   - digest-writer: 신규 발견 기반 이메일 초안 작성
   - qa-reviewer: findings와 초안 검수

### Phase 3: 수집과 검증

1. `source-scout`이 seed 상태와 URL을 검토한다.
2. `call-monitor`가 공식 페이지를 읽고 후보를 생성한다.
3. `index-verifier`가 `index_status`와 근거를 붙인다.
4. 일부 팀원이 실패하면 1회 재시도한다.
5. 재실패 시 누락 사실을 기록하고 다음 단계로 진행한다.

### Phase 4: 초안 작성

1. `digest-writer`가 신규 항목만 묶어 `outbox/email_draft.md`를 작성한다.
2. 불확실 항목은 `검토 필요` 섹션으로 분리한다.
3. 신규 항목이 없으면 0건 보고 초안을 작성한다.

### Phase 5: QA와 마감

1. `qa-reviewer`가 dedupe, 날짜, 필수 필드, 링크, index 근거를 검수한다.
2. 경미한 문제는 수정 후 마감한다.
3. 핵심 근거가 빠진 항목은 검토 필요 섹션으로 이동한다.
4. 최종 결과를 사용자에게 보고한다.

## 데이터 흐름

`config/journals.yml` -> `call-monitor` -> `data/findings.jsonl` -> `index-verifier` -> `digest-writer` -> `outbox/email_draft.md`

`data/seen_items.json`은 신규 여부 판정과 실행 후 상태 갱신에 사용한다.

## 에러 핸들링

| 상황 | 전략 |
|---|---|
| 공식 페이지 일부 접근 실패 | 1회 재시도 후 누락 메모를 남기고 진행 |
| index 근거 부족 | `needs_review`로 낮추고 초안의 검토 필요 섹션으로 이동 |
| 중복 후보 충돌 | 삭제하지 말고 QA 검토 후 하나만 신규 처리 |
| 신규 항목 0건 | 실패가 아니라 정상 실행으로 보고 |

## 테스트 시나리오

### 정상 흐름

1. active seed 4개를 점검한다.
2. 공고 1건 이상을 발견한다.
3. findings를 정규화하고 index 근거를 붙인다.
4. `outbox/email_draft.md`에 신규 공고 요약이 생성된다.

### 에러 흐름

1. Wiley seed 1개가 구조 문제로 파싱 실패한다.
2. 1회 재시도 후에도 실패한다.
3. 해당 seed는 누락 메모로 남기고 나머지 저널로 초안을 작성한다.
4. 최종 보고에 "일부 seed 미수집"을 명시한다.
