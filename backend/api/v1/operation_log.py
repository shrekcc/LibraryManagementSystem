from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from services.operation_log import get_operation_logs, get_user_operation_logs
from core.dependencies import get_current_user
from db.base import get_db
from db.models.user import User

operation_log_router = APIRouter()

@operation_log_router.get("/all", response_model=List[dict])
async def get_all_operation_logs(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "staff"]:
        raise HTTPException(
            status_code=403,
            detail="Not enough permissions"
        )
    logs = get_operation_logs(db, skip=skip, limit=limit)
    return [{"id": log.id, "user_id": log.user_id, "operation_type": log.operation_type,
             "operation_time": log.operation_time, "ip_address": log.ip_address}
            for log in logs]

@operation_log_router.get("/user/{user_id}", response_model=List[dict])
async def get_user_logs_endpoint(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check permissions
    if current_user.id != user_id and current_user.role not in ["admin", "staff"]:
        raise HTTPException(
            status_code=403,
            detail="Not enough permissions"
        )

    logs = get_user_operation_logs(db, user_id)
    return [{"id": log.id, "operation_type": log.operation_type,
             "operation_data": log.operation_data, "operation_time": log.operation_time,
             "ip_address": log.ip_address}
            for log in logs]