from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from jose import JWTError, jwt
from core.config import settings
from db.base import get_db
from services.user import get_user_by_username

app = FastAPI()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/user/login")

@app.get("/debug-borrow")
async def debug_borrow(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        # 解析 token
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")

        # 获取用户
        user = get_user_by_username(db, username)
        if user is None:
            raise HTTPException(status_code=404, detail="User not found")

        return {
            "message": "Success",
            "username": username,
            "user_id": user.id,
            "user_type": type(user).__name__
        }
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)