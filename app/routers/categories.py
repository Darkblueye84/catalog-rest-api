from fastapi import APIRouter, HTTPException, Query, status

from app.deps import AuthDep, DbSession
from app.schemas import CategoryCreate, CategoryRead, CategoryUpdate, PaginatedCategories
from app.services import catalog as catalog_svc

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=PaginatedCategories)
def list_categories(
    _auth: AuthDep,
    db: DbSession,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    q: str | None = None,
) -> PaginatedCategories:
    rows, total = catalog_svc.list_categories(db, limit=limit, offset=offset, q=q)
    return PaginatedCategories(
        categories=[CategoryRead.model_validate(r) for r in rows],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.post("", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
def create_category(_auth: AuthDep, db: DbSession, payload: CategoryCreate) -> CategoryRead:
    try:
        cat = catalog_svc.create_category(db, payload)
    except catalog_svc.ConflictError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    return CategoryRead.model_validate(cat)


@router.get("/{category_id}", response_model=CategoryRead)
def get_category(_auth: AuthDep, db: DbSession, category_id: int) -> CategoryRead:
    try:
        cat = catalog_svc.get_category(db, category_id)
    except catalog_svc.NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return CategoryRead.model_validate(cat)


@router.patch("/{category_id}", response_model=CategoryRead)
def patch_category(
    _auth: AuthDep, db: DbSession, category_id: int, payload: CategoryUpdate
) -> CategoryRead:
    try:
        cat = catalog_svc.update_category(db, category_id, payload)
    except catalog_svc.NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return CategoryRead.model_validate(cat)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(_auth: AuthDep, db: DbSession, category_id: int) -> None:
    try:
        catalog_svc.soft_delete_category(db, category_id)
    except catalog_svc.NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except catalog_svc.ConflictError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc