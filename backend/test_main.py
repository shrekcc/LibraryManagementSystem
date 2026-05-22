from fastapi import FastAPI
from api.v1 import user_router, book_router

app = FastAPI()

app.include_router(user_router, prefix="/api/v1/user", tags=["user"])
app.include_router(book_router, prefix="/api/v1/book", tags=["book"])

@app.get("/")
async def root():
    return {"message": "Library Management System API"}