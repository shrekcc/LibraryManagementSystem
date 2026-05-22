from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.v1.user import user_router
import uvicorn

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

@app.get("/")
async def root():
    return {"message": "Library Management System API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)