from sqlalchemy.orm import Session
from db.models.operation_log import OperationLog

def create_operation_log(db: Session, user_id: int, operation_type: str, operation_data: str = None, ip_address: str = None):
    log = OperationLog(
        user_id=user_id,
        operation_type=operation_type,
        operation_data=operation_data,
        ip_address=ip_address
    )
    db.add(log)
    db.commit()

def get_operation_logs(db: Session, skip: int = 0, limit: int = 100):
    return db.query(OperationLog).order_by(OperationLog.operation_time.desc()).offset(skip).limit(limit).all()

def get_user_operation_logs(db: Session, user_id: int):
    return db.query(OperationLog).filter(OperationLog.user_id == user_id).order_by(OperationLog.operation_time.desc()).all()