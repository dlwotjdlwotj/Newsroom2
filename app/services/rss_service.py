import feedparser

def fetch_rss_items(feed_url: str, limit: int = 5) -> list[dict]:
    """
    RSS 피드에서 최신 기사 정보를 한정된 개수만큼 가져와 구조화된 데이터(리스트)로 반환합니다.
    """
    feed = feedparser.parse(feed_url)
    
    # 1. 예외 처리: 피드를 전혀 파싱하지 못했거나 URL이 잘못된 경우
    # feedparser는 bozo 속성으로 구조 오류를 알려줍니다.
    if getattr(feed, 'bozo', 0) == 1 and not feed.entries:
        return []

    articles = []
    # 2. 슬라이싱을 이용해 필요한 개수(limit)만큼만 반복하여 추출
    for entry in feed.entries[:limit]:
        # summary 속성이 없을 경우 description 속성이라도 찾도록 예방 (.get 연속 활용)
        articles.append({
            "title": entry.get("title", "제목 없음"),
            "link": entry.get("link", ""),
            "published": entry.get("published", None),
            "summary": entry.get("summary", entry.get("description", "내용 없음"))
        })

    return articles
