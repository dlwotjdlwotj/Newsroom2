import json
import google.generativeai as genai
from app.core.config import settings

# API 키 설정
genai.configure(api_key=settings.GEMINI_API_KEY)

# 교육용 및 성능을 고려한 추천 모델: gemini-2.0-flash
MODEL_NAME = 'gemini-2.0-flash'

def summarize_news_items(articles: list[dict]) -> list[dict]:
    """
    여러 뉴스 기사 목록을 받아 한 번에 Gemini API로 요약을 요청합니다.
    안정적인 JSON 응답 파싱을 위해 generation_config의 response_mime_type을 강제합니다.
    """
    
    # 예외 1: API 키가 설정되지 않은 경우 (가짜 값이나 빈 값)
    if not settings.GEMINI_API_KEY or settings.GEMINI_API_KEY == "your_gemini_api_key_here":
        for article in articles:
            article["ai_summary"] = "GEMINI_API_KEY가 설정되지 않았습니다."
            article["why_it_matters"] = "정보 없음"
            article["keywords"] = []
        return articles

    # 입력 기사가 없다면 바로 리턴
    if not articles:
        return articles

    model = genai.GenerativeModel(MODEL_NAME)
    
    # 1. 프롬프트 구성
    # JSON 스키마를 프롬프트에 명확히 설명해 주면 더 좋은 품질을 얻을 수 있습니다.
    prompt = "다음은 사용자에게 제공될 IT 뉴스 기사들의 목록입니다. 각 기사를 읽고 다음 JSON 형식의 배열([])로 응답하세요.\n\n"
    prompt += "응답 JSON 필드 설명:\n"
    prompt += "- ai_summary: 기사의 핵심 내용을 1~2줄로 요약\n"
    prompt += "- why_it_matters: 이 뉴스가 왜 중요한지 1문장으로 핵심만 설명\n"
    prompt += "- keywords: 관련 핵심 키워드 3개 배열\n\n"
    
    prompt += "--- 기사 목록 ---\n"
    for idx, article in enumerate(articles):
        # 토큰 절약을 위해 본문이 너무 길면 첫 500자만 사용
        content = article.get("summary", "")[:500] 
        if not content:
            content = article.get("title", "")
        prompt += f"[{idx + 1}] 제목: {article.get('title')}\n내용: {content}\n\n"

    try:
        # 2. API 호출
        # 최신 SDK에서는 response_mime_type="application/json"을 지원하여
        # 모델이 확실히 JSON 포맷으로 답하도록 강제할 수 있습니다.
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                response_mime_type="application/json",
            )
        )
        
        # 3. JSON 파싱
        # 불필요한 공백 제거 뒤 파이썬 리스트로 변환
        result_text = response.text.strip()
        summaries = json.loads(result_text)
        
        # 4. 원본 기사에 요약 내용 병합
        for idx, article in enumerate(articles):
            if idx < len(summaries):
                summary_data = summaries[idx]
                article["ai_summary"] = summary_data.get("ai_summary", "요약 실패")
                article["why_it_matters"] = summary_data.get("why_it_matters", "중요도 파악 불가")
                article["keywords"] = summary_data.get("keywords", [])
            else:
                # 기사 개수와 요약 개수가 불일치하는 예외 상황 (Fallback)
                article["ai_summary"] = "AI 요약 데이터 누락"
                article["why_it_matters"] = "정보 없음"
                article["keywords"] = []
                
    except json.JSONDecodeError:
        # 예외 2: 응답이 JSON 형식이 아닐 경우 (Fallback)
        for article in articles:
            article["ai_summary"] = "AI 응답 파싱 실패 (마크다운 포맷 오류 등)"
            article["why_it_matters"] = "확인 불가"
            article["keywords"] = []
            
    except Exception as e:
        # 예외 3: 통신 오류, 할당량 초과 등 (Fallback)
        for article in articles:
            article["ai_summary"] = f"AI 요약 처리 중 오류 발생: {str(e)}"
            article["why_it_matters"] = "에러로 인해 요약 실패"
            article["keywords"] = ["Error"]
            
    return articles
