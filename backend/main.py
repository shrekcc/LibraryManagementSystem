from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from core.config import settings
from api.v1.user import user_router
from api.v1.book import book_router
from api.v1.borrow import borrow_router
from api.v1.stats import stats_router

app = FastAPI(
    title="Library Management System",
    description="A library management system API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(user_router, prefix="/api/v1/user", tags=["user"])
app.include_router(book_router, prefix="/api/v1/book", tags=["book"])
app.include_router(borrow_router, prefix="/api/v1/borrow", tags=["borrow"])
app.include_router(stats_router, prefix="/api/v1/stats", tags=["stats"])

@app.get("/")
async def root():
    return {"message": "Library Management System API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}