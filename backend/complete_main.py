from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from jose import JWTError, jwt
from api.v1.user import user_router
import uvicorn
from db.base import get_db
from services.user import get_user_by_username
from core.config import settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/user/login")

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

# 简单的借阅路由
@app.get("/api/v1/borrow/my")
async def get_my_borrow_records(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    try:
        username = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])["sub"]
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication token")

    user = get_user_by_username(db, username)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    from services.borrow_record import get_user_borrow_records
    records = get_user_borrow_records(db, user.id)
    return records

@app.get("/")
async def root():
    return {"message": "Library Management System API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.get("/test-borrow")
async def test_borrow(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        username = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])["sub"]
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = get_user_by_username(db, username)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    from services.borrow_record import get_user_borrow_records
    records = get_user_borrow_records(db, user.id)
    return {
        "user_id": user.id,
        "username": user.username,
        "records_count": len(records),
        "records": records
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)