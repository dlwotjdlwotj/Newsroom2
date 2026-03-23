from fastapi import APIRouter, HTTPException
from app.schemas import NewsroomRequest, NewsroomResponse, NewsItem
from app.services.rss_service import fetch_rss_items
from app.services.summary_service import summarize_news_items

# 관련 엔드포인트를 하나의 라우터로 분리 및 관리
router = APIRouter(
    prefix="/api/news",
    tags=["news"]
)

@router.get("/health")
def health_check():
    """
    뉴스 라우터의 상태를 확인하는 헬스체크 엔드포인트입니다.
    """
    return {"status": "ok", "message": "News router is healthy."}

@router.post("/summarize", response_model=NewsroomResponse)
async def summarize_news_endpoint(request: NewsroomRequest):
    """
    요청된 RSS URL에서 기사를 수집한 뒤 곧바로 AI로 요약하여 완성된 결과를 반환합니다.
    """
    try:
        # 1. RSS에서 기사 목록 가져오기
        articles = fetch_rss_items(request.feed_url, limit=request.limit)
        
        if not articles:
            # 빈 리스트 반환 시 정상 동작이라기보다는 URL이나 피드 오류일 확률이 크므로 400 Bad Request
            raise ValueError("해당 RSS 피드에서 기사를 찾을 수 없거나 파싱에 실패했습니다.")
            
        # 2. 수집된 기사 목록을 통째로 넘겨 한 번에 요약
        articles_with_summary = summarize_news_items(articles)
        
        # 3. Pydantic 스키마(NewsItem) 규격에 맞게 매핑
        final_items = []
        for item in articles_with_summary:
            final_items.append(
                NewsItem(
                    title=item.get("title", ""),
                    link=item.get("link", ""),
                    published=item.get("published"),
                    summary=item.get("summary"),
                    ai_summary=item.get("ai_summary"),
                    why_it_matters=item.get("why_it_matters"),
                    keywords=item.get("keywords", [])
                )
            )
            
        # 4. 최종 결과 응답 객체 반환
        return NewsroomResponse(items=final_items)
        
    except ValueError as e:
         raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
         raise HTTPException(status_code=500, detail=f"서버 내부 오류: {str(e)}")
