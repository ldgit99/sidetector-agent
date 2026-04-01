# 교육공학 SCIE/SSCI 스페셜 이슈 알림 에이전트 연구

## 요약

결론부터 말하면, 교육공학 중심의 SCIE/SSCI급 저널에서 올라오는 스페셜 이슈 또는 Call for Papers 공고를 추적해 이메일 초안으로 정리하는 에이전트는 충분히 만들 수 있다. 다만 이 문제는 "저널 색인 여부 확인"과 "특집호 공고 탐지"가 서로 다른 데이터 소스에 걸쳐 있기 때문에 단일 소스로 해결되지 않는다.

가장 현실적인 구조는 다음 두 층이다.

1. 공식 저널/출판사 페이지를 1차 소스로 모니터링해 신규 공고를 찾는다.
2. 저널의 SCIE/SSCI 자격은 Clarivate 계열 근거 또는 출판사 지표 표기를 보조 근거로 붙여 검증한다.

운영 방식은 하루 1회 배치 감시가 적합하다. 실시간 푸시보다 페이지 구조 변동, 로그인 요구, 저널별 공고 관행 차이에 강하다.

## 문제 정의

이 하네스가 해결하려는 문제는 "교육공학 중심 저널에서 새 특집호 공고가 나오면 놓치지 않고 받아보는 것"이다. 여기서 중요한 제약은 세 가지다.

1. 많은 저널이 특집호 공고를 Crossref, OpenAlex, Web of Science 같은 정형 메타데이터에 독립 레코드로 넣지 않는다.
2. 공고는 저널 본문 페이지, 저널 소개 페이지, 출판사의 calls for papers 허브, journal updates 영역 등 여러 위치에 흩어진다.
3. SCIE/SSCI 여부는 공고 페이지 자체보다 별도의 색인/지표 페이지에서 확인되는 경우가 많다.

따라서 이 문제는 일반 뉴스 수집기가 아니라, "공식 채널 위주 감시 + 정규화 + 색인 보조 검증" 문제로 보는 편이 맞다.

## 공식 소스 지형도

### 1. Springer Nature

- Springer Support는 MyNature 계정으로 저널 이메일 알림과 eTOC를 받을 수 있다고 안내한다.
  - https://support.springer.com/en/support/solutions/articles/6000210920-register-on-nature-com
- Springer 저널 페이지는 `Sign up for alerts`, `Journal updates`, `Calls for papers` 같은 진입점을 둘 수 있다.
  - ETR&D aims and scope: https://link.springer.com/journal/11423/aims-and-scope

해석:

- 알림 기능은 공식적으로 존재한다.
- 하지만 알림 자체가 "특집호 공고만" 따로 분리해 주는 것은 아니므로, 에이전트는 저널 페이지 자체를 읽어 공고 여부를 다시 판단해야 한다.
- Springer는 구조가 비교적 안정적이라 초기 seed에 적합하다.

### 2. Taylor & Francis

- 저널 소개 페이지의 `News, offers and calls for papers` 영역에 공고를 게시하는 패턴이 확인된다.
  - Technology, Pedagogy and Education: https://www.tandfonline.com/journals/rtpe20/about-this-journal

해석:

- 특집호 공고가 저널 단위 소개 페이지에 노출될 가능성이 높다.
- `about-this-journal`과 저널 DOI/issue 페이지를 분리해서 봐야 한다.
- 교육공학 인접 분야에서도 같은 패턴이 반복돼 seed 확장성이 좋다.

### 3. Clarivate / Web of Science

- Clarivate 도움말은 Journal Alerts가 Current Contents Connect 구독 범위 안에서 동작하며, 저널별 alert를 만들 수 있다고 안내한다.
  - Saved searches and alerts: https://webofscience.help.clarivate.com/en-us/Content/saved-searches-alerts.html
- Browse Journals 도움말은 저널을 고르고 `Create a Journal alert`를 만들 수 있다고 설명한다.
  - Browse Journals: https://webofscience.help.clarivate.com/en-us/Content/current-contents/browse-journals.htm

해석:

- Clarivate는 "저널 단위 알림" 보조 채널로는 유용하다.
- 다만 이 채널만으로는 특집호 공고를 안정적으로 분리하기 어렵다.
- 따라서 Clarivate는 1차 탐지 소스가 아니라, coverage 확인과 보조 알림 성격으로 두는 것이 맞다.

## 출판사별 탐지 가능성 평가

| 출판사 | 공식 탐지 포인트 | 자동화 난이도 | 비고 |
|---|---|---:|---|
| Springer Nature | journal home, aims and scope, updates, call for papers, alert sign-up | 낮음~중간 | 구조 반복성이 좋다 |
| Taylor & Francis | about-this-journal, news/offers/calls for papers | 낮음~중간 | 특집호 공고가 명시적으로 보이는 경우가 많다 |
| Wiley | journal homepage, announcements, issue alerts | 중간 | 저널별 편차가 커서 초기엔 seed 수를 제한하는 편이 안전하다 |
| Clarivate | journal alert, browse journals | 보조 채널 | 공고 탐지보다 coverage 확인에 적합 |

핵심 판단:

- 1단계 운영은 Springer + Taylor & Francis 중심으로 시작하는 것이 안정적이다.
- Wiley 계열 저널은 seed에 포함하되, 초기에는 `검토 우선` 상태로 두고 구조가 확인된 저널부터 활성화하는 편이 낫다.

## SCIE/SSCI 판별 전략

### 원칙

저널의 색인 자격과 공고 탐지는 분리해서 다룬다. 공고를 찾은 뒤 그 공고가 속한 저널이 추적 대상인지 따로 검증한다.

### 권장 판정 순서

1. 저널 seed 목록에 사전 등록된 화이트리스트와 대조한다.
2. Clarivate 계열 근거가 있으면 `SCIE` 또는 `SSCI`를 직접 기록한다.
3. 직접 판정이 어려우면 출판사 페이지의 현재 Impact Factor 표기를 보조 근거로 남긴다.
4. 직접 판정이 없고 보조 근거만 있으면 `needs_review`를 표시한다.

### 왜 이렇게 해야 하나

- 실제 운영에서는 색인 정보가 API로 항상 즉시 주어지지 않는다.
- 반면 seed 기반 화이트리스트는 운영 안정성을 높인다.
- `needs_review` 상태를 남기면 자동화가 과도하게 확정적인 판정을 하지 않게 된다.

## 교육공학 중심 seed 저널 제안

초기 seed는 구조가 비교적 안정적이고 교육공학 커뮤니티에서 활용도가 높은 저널 위주로 시작하는 것이 좋다.

### 우선 seed

1. Educational Technology Research and Development
   - 출판사: Springer Nature
   - 공식 페이지: https://link.springer.com/journal/11423/aims-and-scope
   - 용도: Springer 패턴의 기준점

2. Technology, Pedagogy and Education
   - 출판사: Taylor & Francis
   - 공식 페이지: https://www.tandfonline.com/journals/rtpe20/about-this-journal
   - 용도: T&F calls for papers 패턴의 기준점

3. British Journal of Educational Technology
   - 출판사: Wiley
   - 공식 페이지 후보: https://bera-journals.onlinelibrary.wiley.com/journal/14678535
   - 용도: Wiley 대표 교육공학 저널, 초기에는 구조 검토 우선

4. Journal of Computer Assisted Learning
   - 출판사: Wiley
   - 공식 페이지 후보: https://onlinelibrary.wiley.com/journal/13652729
   - 용도: 교육공학/학습기술 교차 영역 seed

### 운영 팁

- seed는 처음부터 많이 늘리지 않는다.
- 출판사 구조별로 1~2종씩 안정화한 뒤 확장한다.
- 각 저널은 `publisher`, `official_url`, `priority`, `index_status`, `index_evidence`, `monitoring_mode`를 함께 저장한다.

## 권장 하네스 구조

### 에이전트 역할

1. `source-scout`
   - 출판사별 공식 진입점과 seed 목록을 관리한다.

2. `call-monitor`
   - seed 저널 페이지를 읽고 특집호 공고 후보를 추출한다.

3. `index-verifier`
   - 저널이 SCIE/SSCI 대상인지 확인하고 근거를 붙인다.

4. `digest-writer`
   - 신규 항목만 골라 이메일 초안을 쓴다.

5. `qa-reviewer`
   - 중복, 날짜, 링크, 근거 누락을 검수한다.

6. `orchestrator`
   - 순서 제어, 실패 재시도 1회, 누락 기록을 담당한다.

### 데이터 구조

- `config/journals.yml`
  - seed 목록과 검증 근거를 저장한다.
- `data/seen_items.json`
  - URL/DOI/title 기반 dedupe 상태를 저장한다.
- `data/findings.jsonl`
  - 배치 실행에서 발견한 공고 레코드를 누적한다.
- `outbox/email_draft.md`
  - 사용자에게 보여줄 최신 이메일 초안을 만든다.

### 발견 레코드 표준 필드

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

## 탐지 규칙

### 허용 소스

1차 소스는 공식 저널 페이지와 공식 출판사 페이지로 한정한다.

이유:

- 메일링 리스트, 블로그, 연구자 개인 SNS는 빠를 수 있지만 오류와 중복이 많다.
- 초기 버전은 정확도가 더 중요하다.

### 핵심 키워드

- `call for papers`
- `special issue`
- `special section`
- `themed issue`
- `guest editor`

### 신규 항목 판정

1. DOI가 있으면 DOI를 최우선 dedupe 키로 사용한다.
2. DOI가 없으면 `source_url + normalized_title`을 사용한다.
3. 제목 정규화 시 대소문자, 중복 공백, 구두점을 제거한다.

## 리스크와 한계

1. 저널마다 공고 위치가 다르다.
   - 해결: publisher 패턴 + journal override를 함께 둔다.

2. Wiley처럼 구조 변동성이 큰 출판사는 초기에 오탐/누락이 생길 수 있다.
   - 해결: `monitoring_mode=review_first` 같은 단계적 활성화 정책을 둔다.

3. SCIE/SSCI 직접 검증이 늘 기계적으로 가능하지 않다.
   - 해결: `needs_review`를 명시하고 seed whitelist를 유지한다.

4. 특집호 공고가 article 형식으로 올라오지 않을 수 있다.
   - 해결: issue/article 페이지뿐 아니라 about, updates, calls 허브도 본다.

## 운영 권고

1. 하루 1회 배치로 시작한다.
2. 신규 발견만 이메일 초안에 넣는다.
3. 불확실 항목은 별도 섹션으로 분리한다.
4. 초기 4개 seed로 안정화한 뒤 범위를 확장한다.

## 최종 결론

이 문제는 "가능한가?" 수준이 아니라, 이미 공식 채널 구조가 확인되는 출판사부터는 바로 운용 가능한 수준이다. 다만 성공 여부는 웹 전체를 긁는 기술보다, 공식 페이지를 seed 기반으로 좁게 추적하고 색인 판정을 보수적으로 다루는 설계에 달려 있다.

따라서 v1은 다음 원칙으로 구현하는 것이 가장 타당하다.

- 공식 페이지만 감시한다.
- 교육공학 중심 소수 seed부터 시작한다.
- SCIE/SSCI 판정은 확정과 검토 필요를 분리한다.
- 결과물은 메일 발송이 아니라 이메일 초안으로 생성한다.
