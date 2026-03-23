from fastapi import FastAPI
from app.routers import news

# 1. FastAPI 애플리케이션 객체 생성
# title 매개변수는 브라우저에서 확인할 수 있는 자동 완성 API 문서(Swagger UI)의 제목을 지정합니다.
app = FastAPI(
    title="My Newsroom API",
    description="초보자 교육용 RSS 뉴스 수집 및 AI 요약 백엔드 서버입니다.",
    version="1.0.0"
)

# 2. 라우터(Router) 연결하기
# 관심사 분리를 위해 만들어 둔 [app/routers/news.py]의 라우터를 앱에 등록합니다.
# 이렇게 include_router()를 호출하면 news 파일 안에 작성했던 기능(API 주소)들이
# 모두 현재 실행 중인 서버에 탑재됩니다.
app.include_router(news.router)

# 3. 최상위(Root) 엔드포인트 정의
# 만약 사용자가 주소창에 'http://localhost:8000/' 처럼 어떤 경로명도 없이 들어왔을 경우
# 서버가 켜져 있는지 확인하고 안내해 주는 제일 기본적인 문구입니다.
@app.get("/")
def read_root():
    return {
        "message": "Welcome to My Newsroom API!",
        "guide": "API 명세서와 테스트 화면은 주소창 끝에 '/docs'를 붙여 접속해보세요."
    }
