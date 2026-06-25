from fastapi import APIRouter

from app.api.answers import router as answers_router
from app.api.auth import router as auth_router
from app.api.exams import router as exams_router
from app.api.questions import router as questions_router
from app.api.stats import router as stats_router
from app.api.users import router as users_router

router = APIRouter()

router.include_router(auth_router)
router.include_router(questions_router)
router.include_router(exams_router)
router.include_router(answers_router)
router.include_router(stats_router)
router.include_router(users_router)


@router.get("/health")
async def health_check():
    return {"status": "ok"}
