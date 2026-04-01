---
name: education-special-issue-monitor
description: "교육공학 저널의 special issue, special section, themed issue, call for papers 공고를 공식 저널/출판사 페이지에서 찾고 정규화하는 스킬. 교육공학 SSCI/SCIE 저널 특집호, CFP, guest editor 공고, 저널 공식 페이지 모니터링, 신규 공고 추적, 이메일 초안용 발견 레코드가 필요하면 반드시 이 스킬을 사용할 것. 일반 뉴스레터 수집이나 비공식 소스 탐색에는 쓰지 않는다."
---

# Education Special Issue Monitor

교육공학 중심 저널의 스페셜 이슈 공고를 공식 채널에서 찾고 표준 레코드로 정리하라.

## 목표

- 공식 저널/출판사 페이지에서만 공고를 찾는다.
- 공고와 저널 색인 자격을 분리해서 다룬다.
- 이메일 초안에 바로 쓸 수 있는 표준 필드를 만든다.

## 입력

- `config/journals.yml`
- `data/seen_items.json`
- 실행 대상 저널 또는 전체 seed

## 절차

1. `config/journals.yml`에서 활성 seed를 읽어라.
2. 저널별 `monitoring_urls`와 `publisher_patterns`를 확인하라.
3. 공식 페이지에서 다음 키워드를 우선 탐지하라.
   - `call for papers`
   - `special issue`
   - `special section`
   - `themed issue`
   - `guest editor`
4. 후보가 보이면 제목, 링크, 날짜, guest editor, 원문 근거를 추출하라.
5. `references/schema.md`의 발견 레코드 형식으로 정규화하라.
6. DOI가 있으면 DOI를 dedupe 키로, 없으면 `source_url + normalized_title`을 dedupe 키로 삼아라.
7. 신규 여부는 `data/seen_items.json`과 대조하라.
8. 색인 자격은 직접 확정하지 말고 `index_status`를 임시 값 또는 빈 값으로 두고 `index-verifier`에 넘겨라.

## 소스 규칙

- 공식 저널 사이트와 공식 출판사 페이지만 1차 소스로 사용하라.
- ResearchGate, 블로그, 개인 SNS, 메일링 재게시물은 근거로 쓰지 말라.
- 공식 페이지라도 공고와 무관한 일반 issue alert는 findings로 올리지 말라.

## 출력 규칙

- 신규 후보는 모두 남기되 `confidence`를 붙여라.
- 날짜가 애매하면 억지로 ISO 형식으로 확정하지 말고 원문을 `notes`에 남겨라.
- 링크가 기사 본문인지 소개 페이지인지 구분해서 기록하라.

## 품질 기준

- 키워드 일치만으로 확정하지 않는다.
- `Special issue`가 과거 완료 호인지 현재 모집 공고인지 맥락을 확인한다.
- guest editor가 보이면 strong signal로 간주한다.

## 레퍼런스

- 출판사별 관찰 포인트: `references/publishers.md`
- 발견 레코드 스키마: `references/schema.md`
- seed 운영 원칙: `references/seed-policy.md`
