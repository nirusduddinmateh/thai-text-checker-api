from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.text_route import router as text_router


app = FastAPI(
    title="Thai Text Checker API",
    version="1.0.0",
    description="API service for checking and correcting Thai text.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(text_router)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}