from fastapi import APIRouter

from app.api.deps import CurrentUser, SessionDep
from app.schemas.dto import RecommendationRequest, RecommendationResponse
from app.services.recommendation_service import RecommendationService

router = APIRouter(prefix="/api/recommendations", tags=["Yapay Zekâ Önerisi"])


@router.post("", response_model=list[RecommendationResponse])
def recommend(body: RecommendationRequest, session: SessionDep, user: CurrentUser):
    return RecommendationService(session).recommend(user, body.query)
