# Education Special Issue Monitor for Educational Technology Journals

교육공학 중심 SCIE/SSCI급 저널의 스페셜 이슈와 Call for Papers 공고를 공식 채널에서 추적하고, 사람이 검토할 수 있는 이메일 초안으로 정리하기 위한 하네스 저장소다.

이 프로젝트는 "특집호 공고 탐지"와 "저널 색인 자격 검증"을 분리해서 다룬다. 특집호 공고는 공식 저널/출판사 페이지에서 찾고, SCIE/SSCI 자격은 별도 근거를 붙여 보수적으로 검증한다.

## What This Repo Contains

- 조사 문서: `research.md`
- 전체 구현 계획: `plan.md`
- 하네스 에이전트 정의: `.claude/agents/`
- 하네스 스킬 정의:
  - `.claude/skills/education-special-issue-monitor/`
  - `.claude/skills/education-special-issue-orchestrator/`
- 실행 코드: `src/sidetector/`
- 운영 스크립트: `scripts/`
- 테스트 코드와 fixture: `tests/`
- 초기 seed 설정: `config/journals.yml`
- 알림 설정: `config/notifications.yml`
- 상태/출력 파일:
  - `data/seen_items.json`
  - `data/findings.jsonl`
  - `outbox/email_draft.md`
  - `outbox/email_payload.json`
  - `outbox/manual_review.md`
  - `reports/latest_run.json` (runtime artifact)
  - `_workspace/runs/*.md` (runtime artifact)

## Project Goal

이 저장소의 v1 목표는 아래와 같다.

1. 교육공학 중심 seed 저널을 관리한다.
2. 공식 저널 페이지에서 신규 스페셜 이슈 공고 후보를 찾는다.
3. 중복을 제거하고 findings를 누적 저장한다.
4. 저널의 SCIE/SSCI 자격을 보수적으로 판정한다.
5. 신규 발견만 이메일 초안으로 정리한다.
6. 접근 제한이 걸린 저널은 수동 검토 큐로 분리한다.
7. 수신자 설정과 발송 payload를 남겨 후속 메일 전송 자동화에 연결한다.

## Current Status

현재는 문서, 하네스, 실행 코드, 테스트, 운영 스크립트가 모두 준비된 상태다.

- 완료:
  - 문제 조사 및 운영 원칙 정리
  - 하네스 에이전트/스킬 정의
  - seed 데이터 구조 설계
  - 수신자 설정 파일과 발송 payload 구조 설계
  - Python 실행 엔진과 CLI 구현
  - 출판사별 파서 초안 구현
  - dedupe, findings 저장, email draft 생성 구현
  - 실행 리포트 JSON/Markdown 생성 기능 추가
  - manual review 큐 생성 기능 추가
  - primary/alternate source attempt 단위 상태 기록 기능 추가
  - fixture 기반 통합 테스트와 CLI/스크립트 테스트 추가
  - Windows용 수동 실행 및 스케줄러 등록 스크립트 추가
- 현재 라이브 검증 기준:
  - Springer Nature: 공고 감지 가능
  - Taylor & Francis: bot protection으로 공식 경로 차단
  - Wiley: 저널 홈은 차단되지만 일부 공식 feed fallback은 접근 가능
- 기본 수신자:
  - `dongkuklee99@gmail.com`
- 아직 보강이 필요한 부분:
  - 실제 라이브 페이지 기반 검증 확대
  - Wiley feed에서 특집호 신호를 더 잘 잡는 규칙 보강
  - bot protection 우회 또는 대체 수집 경로 실사용 검증
  - Gmail API나 SMTP 같은 실제 메일 발송 연결

## Design Principles

- 공식 소스만 1차 소스로 사용한다.
- 교육공학 중심 소수 seed부터 시작한다.
- 색인 자격은 확정값과 `needs_review`를 분리한다.
- 결과물은 자동 발송이 아니라 이메일 초안과 수동 검토 큐다.
- 하루 1회 배치 실행을 기본 운영 모델로 둔다.
- 실패 자체도 운영 신호로 간주해 source attempt 단위로 기록한다.
- 수신자는 설정 파일로 분리해 코드 수정 없이 바꿀 수 있게 한다.

## Initial Seed Journals

초기 대상 저널은 `config/journals.yml`에 정의되어 있다.

- Educational Technology Research and Development
- Technology, Pedagogy and Education
- British Journal of Educational Technology
- Journal of Computer Assisted Learning

각 seed는 아래 보조 메타데이터를 포함할 수 있다.

- `manual_check_urls`
- `alternate_official_channels`

이 필드는 bot protection 또는 파서 미지원 시 운영자가 바로 다음 액션을 취할 수 있도록 manual review 큐에 노출된다.

## Notification Settings

`config/notifications.yml`은 기본 수신자와 발송 모드를 관리한다.

기본 필드:

- `recipient_email`
- `subject_prefix`
- `delivery_mode`

현재 기본 설정은 `dongkuklee99@gmail.com`으로 되어 있다. 실행이 끝나면 이 값이 `outbox/email_draft.md`와 `outbox/email_payload.json`에 반영된다.

## Data Model

### Seed config

`config/journals.yml`은 저널별 공식 URL, 출판사, 모니터링 우선순위, 색인 상태, 패턴 정보를 담는다.

추가 운영 필드:

- `manual_check_urls`: 브라우저로 직접 확인할 공식 경로
- `alternate_official_channels`: RSS, alerts, journal information 같은 대체 공식 채널

### Seen state

`data/seen_items.json`은 이전 실행에서 확인한 공고의 dedupe 상태를 저장한다.

우선순위:

1. DOI가 있으면 DOI 사용
2. 없으면 `source_url + normalized_title` 사용

### Findings

`data/findings.jsonl`은 배치 실행에서 발견한 공고 레코드를 한 줄씩 누적한다.

기본 필드:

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

### Email draft

`outbox/email_draft.md`는 사람이 바로 검토할 수 있는 최신 이메일 초안이다. 수신자와 제목도 함께 기록된다.

### Email payload

`outbox/email_payload.json`은 실제 메일 발송 연결용 payload다.

포함 내용:

- `to`
- `subject`
- `delivery_mode`
- `run_id`
- `generated_at`
- `new_findings_count`
- `body_markdown`

### Manual review queue

`outbox/manual_review.md`는 `bot_protected`, `error`, `partial_error` 저널을 따로 정리하는 운영용 큐다.

포함 내용:

- 저널 상태
- 시도한 URL 수
- source attempt별 경로와 결과
- 수동 확인 URL
- 대체 공식 채널
- 다음 액션 제안
- 원본 에러 메시지

### Run reports

- `reports/latest_run.json`: 가장 최근 실행 요약
- `_workspace/runs/<run_id>.md`: 실행별 Markdown 리포트

두 파일은 런타임 산출물이므로 `.gitignore`로 제외된다.

각 run report에는 저널별 `attempts` 배열이 포함되며, 각 시도에 대해 아래를 남긴다.

- `url`
- `source_kind` (`primary` 또는 `alternate`)
- `status` (`ok`, `no_signal`, `error`)
- `findings_count`
- `errors`

## Harness Layout

### Agents

- `source-scout`
- `call-monitor`
- `index-verifier`
- `digest-writer`
- `qa-reviewer`
- `orchestrator`

### Skills

- `education-special-issue-monitor`
- `education-special-issue-orchestrator`

## How to Run

### Fixture-based run

```bash
PYTHONPATH=src python -m sidetector.cli --include-review-first --fixture-dir tests/fixtures --json
```

PowerShell 예시:

```powershell
$env:PYTHONPATH='src'
python -m sidetector.cli --include-review-first --fixture-dir tests/fixtures --json
```

### Live dry-run

```powershell
$env:PYTHONPATH='src'
python -m sidetector.cli --include-review-first --dry-run --json
```

### PowerShell run script

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_monitor.ps1 -IncludeReviewFirst
```

특정 작업공간이나 특정 저널만 실행할 수도 있다.

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_monitor.ps1 -Root . -Journal "Technology, Pedagogy and Education" -Json
```

### Register a daily scheduled task on Windows

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install_daily_task.ps1 -Time 08:00 -IncludeReviewFirst
```

### Remove the scheduled task

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\remove_daily_task.ps1
```

### Test suite

```bash
python -m pytest -q tests --basetemp=C:\Users\user\pytest-temp-run
```

## Roadmap

구현 우선순위는 아래와 같다.

1. 라이브 페이지 검증 확대
2. Wiley feed에서 특집호 패턴 강화
3. bot protection 대체 경로 실사용 검증
4. Gmail API 또는 SMTP 연결로 실제 메일 발송 자동화
5. 운영 로그와 관측성 강화

더 자세한 계획은 `plan.md`를 기준 문서로 사용한다.

## References

- 상세 조사: `research.md`
- 구현 계획: `plan.md`

## Notes for GitHub

이 저장소를 GitHub에 올릴 때는 아래를 함께 확인하는 것이 좋다.

- seed 링크가 모두 공식 URL인지 점검
- fixture와 예시 데이터에 민감 정보가 없는지 확인
- 수신자 메일 주소를 공개 저장소에 둘지 여부를 검토
- 런타임 리포트와 임시 산출물은 `.gitignore`로 제외되므로 필요 시 별도 보관
- bot protection으로 막힌 출판사에 대한 수동 검토 프로세스를 운영 문서로 보강
- 라이브 실행에 필요한 환경 변수나 스케줄링 방법을 후속 문서로 보강

현재 상태에서는 fixture 기반 검증, source attempt 단위 관측성, manual review 큐, 수신자 설정과 발송 payload까지 포함된 실행 가능한 저장소이며, 라이브 웹 검증과 실제 메일 발송 연결은 다음 단계 과제로 남아 있다.
