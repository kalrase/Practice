"""
GroupItem - FastAPI Application Entry Point
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.config import settings
from src.api import question_import, question, auth, exam, answer, user, stats, wrong_question, favorite_question

app = FastAPI(
    title=settings.app_name,
    description="在线考试/练习系统 - API 服务",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router)
app.include_router(question_import.router)
app.include_router(question.router)
app.include_router(exam.router)
app.include_router(answer.router)
app.include_router(user.router)
app.include_router(stats.router)
app.include_router(wrong_question.router)
app.include_router(favorite_question.router)


@app.get("/", tags=["health"])
def root():
    return {"status": "ok", "service": settings.app_name}


@app.get("/health", tags=["health"])
def health():
    return {"status": "healthy"}
