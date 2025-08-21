# Korean G2P Server

한국어 텍스트를 TTS용 음소(Phoneme)로 변환하는 FastAPI 기반 서버입니다.

## 프로젝트 구조

```
korean-g2p-server/
├── main.py              # FastAPI 서버 메인 코드
├── test_main.py         # 단위 테스트 코드
├── requirements.txt     # Python 의존성 패키지
├── test_report.html     # HTML 테스트 리포트
└── README.md           # 프로젝트 문서
```

## 의존성

### 런타임 의존성
- **FastAPI**: 웹 API 프레임워크
- **uvicorn**: ASGI 서버
- **g2pkk**: 한국어 G2P(Grapheme-to-Phoneme) 변환 라이브러리

### 테스트 의존성
- **pytest**: 테스트 프레임워크
- **pytest-asyncio**: 비동기 테스트 지원
- **httpx**: HTTP 클라이언트 테스트
- **pytest-cov**: 코드 커버리지 측정
- **pytest-html**: HTML 테스트 리포트 생성

## 설치 및 실행

### 1. 의존성 설치
```bash
pip install -r requirements.txt
```

### 2. 서버 실행
```bash
# 방법 1: uvicorn으로 실행 (권장)
uvicorn main:app --host 0.0.0.0 --port 8000

# 방법 2: Python 직접 실행
python main.py
```

서버는 `http://localhost:8000`에서 실행됩니다.

## 단위 테스트

이 프로젝트는 포괄적인 단위 테스트를 포함하고 있습니다.

### 테스트 실행

```bash
# 기본 테스트 실행
pytest test_main.py

# 상세한 출력과 함께 실행
pytest test_main.py -v

# 코드 커버리지와 함께 실행
pytest test_main.py --cov=main --cov-report=term-missing

# HTML 리포트 생성
pytest test_main.py --html=test_report.html --self-contained-html
```

### 테스트 구성

총 **17개의 테스트**로 구성되어 있으며, 다음과 같은 영역을 다룹니다:

#### TestKoreanG2PAPI (11개 테스트)
- **API 엔드포인트 기본 기능**
  - 루트 엔드포인트 응답 검증
  - G2P 변환 엔드포인트 정상 동작
  - 파라미터 검증 및 에러 처리 (422 에러)

- **한국어 G2P 변환 정확성**
  - 기본 한글 텍스트 변환
  - 발음 변화 규칙 적용 (국물→궁물, 입니다→임니다 등)
  - 숫자 및 영어 혼합 텍스트 처리

- **엣지 케이스 처리**
  - 빈 문자열, 공백 전용 텍스트
  - 특수문자, 유니코드 문자 처리
  - 긴 텍스트 처리
  - 예외 상황 처리 (모킹 사용)

#### TestG2PLibraryIntegration (3개 테스트)
- G2P 라이브러리 인스턴스 생성 검증
- G2P 기본 기능 및 일관성 검증

#### TestAppConfiguration (3개 테스트)
- FastAPI 앱 설정 검증 (제목, 버전)
- OpenAPI 스키마 생성 검증
- API 문서 엔드포인트 접근성 검증

### 테스트 결과

- **전체 테스트 통과율**: 100% (17/17 통과)
- **코드 커버리지**: 94% (17줄 중 16줄)
- **미커버 라인**: `if __name__ == "__main__"` 블록의 `uvicorn.run` 호출부

```
============================== 17 passed in 1.41s ==============================

Name      Stmts   Miss  Cover   Missing
---------------------------------------
main.py      17      1    94%   26
---------------------------------------
TOTAL        17      1    94%
```

### 검증된 발음 변화 규칙

테스트를 통해 다음 한국어 음성학 규칙들이 올바르게 적용됨을 확인했습니다:

- **비음화**: 국물 → 궁물, 입니다 → 임니다, 밥물 → 밤물
- **연음**: 한국어 → 한구거
- **숫자 읽기**: 2024년 → 이처니십싸년, 12시 30분 → 열두시 삼십뿐
- **외래어 처리**: Hello 안녕 → 헐로 안녕

## API 명세

### GET /g2p

한국어 텍스트를 음소로 변환합니다.

**요청**
- Method: `GET`
- URL: `/g2p`
- Query Parameter:
  - `korean` (string, required): 변환할 한국어 텍스트

**응답**
```json
{
  "korean": "입력된 한국어 텍스트",
  "phonemes": "변환된 음소"
}
```

**예시**
```bash
curl -G "http://localhost:8000/g2p" --data-urlencode "korean=안녕하세요"
```

```json
{
  "korean": "안녕하세요",
  "phonemes": "안녕하세요"
}
```

### GET /

서버 상태를 확인합니다.

**응답**
```json
{
  "message": "Korean G2P API Server"
}
```

## 테스트 케이스

### 1. 기본 한국어 텍스트
```bash
# 기본 인사말
curl -G "http://localhost:8000/g2p" --data-urlencode "korean=안녕하세요"
# 응답: {"korean":"안녕하세요","phonemes":"안녕하세요"}

curl -G "http://localhost:8000/g2p" --data-urlencode "korean=감사합니다"
# 응답: {"korean":"감사합니다","phonemes":"감사함니다"}

curl -G "http://localhost:8000/g2p" --data-urlencode "korean=좋은 아침입니다"
# 응답: {"korean":"좋은 아침입니다","phonemes":"조으 나치밈니다"}
```

### 2. 발음 변화 테스트
한국어의 음성학적 규칙이 적용된 변환을 확인합니다.

```bash
# ㄱ+ㅁ → ㅇㅁ 변화
curl -G "http://localhost:8000/g2p" --data-urlencode "korean=국물"
# 응답: {"korean":"국물","phonemes":"궁물"}

# ㅂ+ㄴ → ㅁㄴ 변화
curl -G "http://localhost:8000/g2p" --data-urlencode "korean=입니다"
# 응답: {"korean":"입니다","phonemes":"임니다"}

# ㅂ+ㅁ → ㅁㅁ 변화
curl -G "http://localhost:8000/g2p" --data-urlencode "korean=밥물"
# 응답: {"korean":"밥물","phonemes":"밤물"}

# 연음 현상
curl -G "http://localhost:8000/g2p" --data-urlencode "korean=한국어"
# 응답: {"korean":"한국어","phonemes":"한구거"}
```

### 3. 숫자 및 혼합 콘텐츠
```bash
# 숫자 읽기
curl -G "http://localhost:8000/g2p" --data-urlencode "korean=2024년"
# 응답: {"korean":"2024년","phonemes":"이처니십싸년"}

# 시간 표현
curl -G "http://localhost:8000/g2p" --data-urlencode "korean=12시 30분"
# 응답: {"korean":"12시 30분","phonemes":"열두시 삼십뿐"}

# 한영 혼합
curl -G "http://localhost:8000/g2p" --data-urlencode "korean=Hello 안녕"
# 응답: {"korean":"Hello 안녕","phonemes":"헐로 안녕"}
```

### 4. 엣지 케이스
```bash
# 빈 문자열
curl -G "http://localhost:8000/g2p" --data-urlencode "korean="
# 응답: {"korean":"","phonemes":""}

# 공백만 있는 경우
curl -G "http://localhost:8000/g2p" --data-urlencode "korean=   "
# 응답: {"korean":"   ","phonemes":"   "}
```

## 사용 예시

### Python 클라이언트
```python
import requests

# 기본 사용법
response = requests.get("http://localhost:8000/g2p", params={"korean": "안녕하세요"})
result = response.json()
print(f"원문: {result['korean']}")
print(f"음소: {result['phonemes']}")
```

### JavaScript/Node.js 클라이언트
```javascript
const fetch = require('node-fetch');

async function convertToPhonemes(korean) {
    const url = new URL('http://localhost:8000/g2p');
    url.searchParams.append('korean', korean);
    
    const response = await fetch(url);
    const result = await response.json();
    
    console.log(`원문: ${result.korean}`);
    console.log(`음소: ${result.phonemes}`);
    return result;
}

convertToPhonemes('안녕하세요');
```

## 특징

- **실시간 변환**: g2pkk 라이브러리를 사용한 빠른 음소 변환
- **발음 규칙 적용**: 한국어의 음성학적 변화 규칙 자동 적용
- **다양한 입력 지원**: 순수 한글, 숫자, 영어 혼합 텍스트 처리
- **RESTful API**: 간단한 GET 요청으로 사용 가능
- **에러 처리**: 변환 실패 시 에러 메시지 반환

## 라이선스

이 프로젝트는 개인 프로젝트입니다.

## 기여

버그 리포트나 기능 제안은 이슈로 등록해 주세요.