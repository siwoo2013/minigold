# GitHub → Render 배포 순서

## A. GitHub
1. GitHub에서 `minigold-web` 빈 Repository 생성
2. 받은 ZIP 압축 해제
3. `minigold_v1` 폴더 안 파일 전체를 Repository에 업로드
4. `.env`, 비밀번호, API 키는 절대 GitHub에 업로드하지 않기

## B. Render PostgreSQL
1. Render Dashboard → New → PostgreSQL
2. DB 생성
3. Web Service와 같은 Region 권장
4. 생성 후 Internal Database URL 확인

## C. Render Web Service
1. New → Web Service
2. Git Provider에서 GitHub 연결
3. `minigold-web` Repository 선택
4. Branch: `main`
5. Runtime: Python
6. Build Command: `pip install -r requirements.txt`
7. Start Command: `gunicorn app:app`

## D. 환경변수
Render Web Service → Environment
- `DATABASE_URL`: PostgreSQL의 Internal Database URL
- `SECRET_KEY`: 임의의 긴 랜덤 문자열
- `ADMIN_ID`: 관리자 아이디
- `ADMIN_PASSWORD`: 관리자 비밀번호

## E. 배포 후 확인
- `/` 홈
- `/register` 회원가입
- `/shop` 구매페이지
- `/orders` 주문내역
- `/minigold` 캐쉬/투자
- `/admin/login` 관리자

## F. 관리자 테스트 흐름
1. 회원 A 가입 → 추천코드 확인
2. 회원 B 가입 때 A 추천코드 입력
3. B가 상품 주문
4. 관리자 주문관리에서 B 주문을 `배송중`으로 변경
5. B 구매 CASH 적립 확인
6. A에게 B 구매금액의 10% 추천 CASH 적립 확인
7. 동일 주문을 다시 저장해도 중복 적립되지 않는지 확인
