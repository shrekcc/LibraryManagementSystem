from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from schemas.category import CategoryCreate, CategoryResponse, CategoryUpdate
from services.category import get_categories, get_category, create_category, update_category, delete_category
from services.operation_log import create_operation_log
from core.dependencies import get_current_user
from db.base import get_db
from db.models.user import User

category_router = APIRouter()

@category_router.post("/", response_model=CategoryResponse)
async def create_category_endpoint(
    category: CategoryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check if category with same name already exists
    from services.category import get_category_by_name
    existing_category = get_category_by_name(db, category.name)
    if existing_category:
        raise HTTPException(
            status_code=400,
            detail="Category with this name already exists"
        )

    db_category = create_category(db=db, category=category)

    create_operation_log(
        db=db,
        user_id=current_user.id,
        operation_type="CREATE",
        operation_data=f"Category created: {category.name}"
    )

    return db_category

@category_router.get("/", response_model=List[CategoryResponse])
async def get_categories_endpoint(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    categories = get_categories(db, skip=0, limit=100)
    return categories

@category_router.get("/{category_id}", response_model=CategoryResponse)
async def get_category_endpoint(
    category_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    category = get_category(db, category_id=category_id)
    if category is None:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )
    return category

@category_router.put("/{category_id}", response_model=CategoryResponse)
async def update_category_endpoint(
    category_id: int,
    category_update: CategoryUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    category = get_category(db, category_id=category_id)
    if category is None:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    # Check if category name is being changed and already exists
    if category_update.name and category_update.name != category.name:
        from services.category import get_category_by_name
        existing_category = get_category_by_name(db, category_update.name)
        if existing_category:
            raise HTTPException(
                status_code=400,
                detail="Category with this name already exists"
            )

    updated_category = update_category(db, category_id, category_update.dict(exclude_unset=True))
    if not updated_category:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    create_operation_log(
        db=db,
        user_id=current_user.id,
        operation_type="UPDATE",
        operation_data=f"Category updated: {updated_category.name}"
    )

    return updated_category

@category_router.delete("/{category_id}")
async def delete_category_endpoint(
    category_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    category = get_category(db, category_id=category_id)
    if category is None:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    # Check if user has permission (admin only)
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Not enough permissions"
        )

    # Check if category has books
    from services.book import get_books
    books = get_books(db, category_id=category_id)
    if books:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete category with books"
        )

    delete_category(db, category_id)

    create_operation_log(
        db=db,
        user_id=current_user.id,
        operation_type="DELETE",
        operation_data=f"Category deleted: {category.name}"
    )

    return {"message": "Category deleted successfully"}