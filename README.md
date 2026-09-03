# MINI GOLD V1 초안

소금 쇼핑 + 추천 1대 적립 + MINI GOLD CASH + 투자 계산 + 관리자 배송처리를 묶은 Flask 웹앱 초안입니다.

## 핵심 기능
- 회원가입 / 로그인 / 추천코드
- 관리자 등록 상품 쇼핑
- 주문 배송지 입력 / 주문내역
- 관리자 주문 상태 및 송장번호 입력
- 배송중/배송완료 시 구매 CASH 적립 + 1대 추천인 10% 적립
- 보유 CASH에서 최소 100,000 CASH 투자
- V1 기준 일 0.5% 계산 로직
- 공지사항 / 샘플 배너 / 상품 이미지
- 로컬 SQLite / Render PostgreSQL 자동 대응

> 주의: 현재 주문 버튼은 실제 카드/계좌 결제 PG가 연결되지 않은 기능 초안입니다. 또한 CASH의 실제 현금성, 확정수익 제공, 환급 구조 등은 실제 서비스 출시 전에 관련 법률/회계/전자금융/유사수신/방문판매 규제 검토가 필요합니다.

## 로컬 실행
```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
python app.py
```
브라우저: http://127.0.0.1:5000

관리자 기본 계정(로컬 테스트 전용):
- ID: admin
- PW: admin1234

## GitHub 업로드 (웹에서 가장 쉬운 방법)
1. GitHub 로그인 → New repository
2. Repository name 예: `minigold-web`
3. 빈 저장소 생성
4. `Add file` → `Upload files`
5. 이 ZIP을 먼저 압축 해제한 뒤 **폴더 안의 파일 전체**를 업로드
6. Commit changes

## Git 명령어로 업로드
```bash
git init
git add .
git commit -m "MINI GOLD V1 initial"
git branch -M main
git remote add origin https://github.com/본인계정/minigold-web.git
git push -u origin main
```

## Render 배포
### 1) PostgreSQL 생성
Render Dashboard → New → PostgreSQL → 생성 후 Database의 Internal Database URL을 복사합니다.

### 2) Web Service 생성
Render Dashboard → New → Web Service → GitHub 연결 → `minigold-web` 선택

- Runtime: Python
- Build Command: `pip install -r requirements.txt`
- Start Command: `gunicorn app:app`

### 3) Environment Variables
- `DATABASE_URL` = 위 PostgreSQL Internal Database URL
- `SECRET_KEY` = 길고 랜덤한 문자열
- `ADMIN_ID` = 원하는 관리자 ID
- `ADMIN_PASSWORD` = 강한 관리자 비밀번호

Deploy 후 생성되는 `https://xxxx.onrender.com` 주소로 접속합니다.

## V1 운영 전에 바꿀 부분
- 실제 회사명 / 로고 / 주소 / 고객센터
- 실제 상품사진 / 상세설명 / 가격 / 재고
- 본인 구매 CASH 적립률 (현재 샘플은 구매금액 100%)
- 실제 PG 결제 연동 및 결제검증
- 취소/환불 시 CASH 회수 규칙
- 배송 API / 택배 조회 API
- 관리자 권한 강화 / CSRF / 감사로그
- 투자/수익 기능의 실제 서비스 법률 검토 및 운영정책 확정

## V1.2 추가
- 마이페이지: 주문 이력 / 구매 이력 / 추천 1대 / 캐쉬 이력 / 투자 이력
- 마이페이지 전용 추천링크 생성 및 복사
- `/r/<추천코드>` 링크 유입 시 회원가입 추천코드 자동등록
- 관리자 송장 저장 후 저장 버튼 비활성 / 수정 버튼 활성
