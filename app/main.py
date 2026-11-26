import os

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.models import RecommendationRequest, RecommendationResponse
from app.llm_agent import generate_recommendation


app = FastAPI(
    title="Content Discovery Agent",
    description="LLM-powered semantic search and recommendation engine for streaming media.",
    version="1.0.0"
)


# CORS configuration
# Keep localhost available for local development.
default_origins = ["http://localhost:5173"]

configured_origins = [
    origin.strip().rstrip("/")
    for origin in os.getenv("FRONTEND_ORIGINS", "").split(",")
    if origin.strip()
]

allowed_origins = list(set(default_origins + configured_origins))

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
def health_check():
    """Endpoint for infrastructure observability and health tracking."""
    return {
        "status": "healthy",
        "service": "content-discovery-agent"
    }


@app.post("/recommend", response_model=RecommendationResponse)
def get_recommendations(request: RecommendationRequest):
    """
    Accepts a natural language query, searches the vector database,
    and returns LLM-curated movie recommendations.
    """
    summary, recommended_movies = generate_recommendation(
        query=request.query,
        top_k=request.top_k
    )

    return {
        "llm_summary": summary,
        "recommendations": recommended_movies
    }
