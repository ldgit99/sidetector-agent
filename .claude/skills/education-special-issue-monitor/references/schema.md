# 발견 레코드 스키마

다음 필드를 기본으로 사용하라.

```json
{
  "journal_title": "",
  "publisher": "",
  "index_status": "",
  "source_url": "",
  "announcement_type": "",
  "announcement_title": "",
  "deadline": "",
  "guest_editors": [],
  "published_date": "",
  "matched_keywords": [],
  "confidence": "",
  "notes": ""
}
```

## 필드 규칙

- `journal_title`: seed의 정규 저널명을 사용한다.
- `publisher`: `Springer Nature`, `Taylor & Francis`, `Wiley`처럼 표준화한다.
- `index_status`: `SCIE`, `SSCI`, `SCIE|SSCI`, `needs_review`, `pending`
- `source_url`: 공고가 실제로 발견된 공식 URL
- `announcement_type`: `call_for_papers`, `special_issue`, `special_section`, `themed_issue`
- `announcement_title`: 공고 제목 원문
- `deadline`: 가능하면 ISO 날짜, 불확실하면 빈 값
- `guest_editors`: 이름 목록
- `published_date`: 확인 가능하면 ISO 날짜
- `matched_keywords`: 매칭된 키워드 배열
- `confidence`: `high`, `medium`, `low`
- `notes`: 날짜 원문, 근거 문장, 파싱 불확실성

## dedupe 키

1. DOI가 있으면 `doi:{value}`
2. 없으면 `url_title:{source_url}::{normalized_title}`

`normalized_title`은 소문자화 후 구두점과 중복 공백을 제거한 값을 쓴다.
