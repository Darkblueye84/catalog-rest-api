from fastapi import APIRouter, HTTPException, Query, status

from app.deps import AuthDep, DbSession
from app.schemas import ItemCreate, ItemRead, ItemUpdate, PaginatedItems
from app.services import catalog as catalog_svc

router = APIRouter(prefix="/items", tags=["items"])


@router.get("", response_model=PaginatedItems)
def list_items(
    _auth: AuthDep,
    db: DbSession,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    category_id: int | None = None,
    sku: str | None = None,
    q: str | None = None,
) -> PaginatedItems:
    rows, total = catalog_svc.list_items(
        db, limit=limit, offset=offset, category_id=category_id, sku=sku, q=q
    )
    return PaginatedItems(
        items=[ItemRead.model_validate(r) for r in rows],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.post("", response_model=ItemRead, status_code=status.HTTP_201_CREATED)
def create_item(_auth: AuthDep, db: DbSession, payload: ItemCreate) -> ItemRead:
    try:
        item = catalog_svc.create_item(db, payload)
    except catalog_svc.ConflictError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    except catalog_svc.NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return ItemRead.model_validate(item)


@router.get("/{item_id}", response_model=ItemRead)
def get_item(_auth: AuthDep, db: DbSession, item_id: int) -> ItemRead:
    try:
        item = catalog_svc.get_item(db, item_id)
    except catalog_svc.NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return ItemRead.model_validate(item)


@router.patch("/{item_id}", response_model=ItemRead)
def patch_item(_auth: AuthDep, db: DbSession, item_id: int, payload: ItemUpdate) -> ItemRead:
    try:
        item = catalog_svc.update_item(db, item_id, payload)
    except catalog_svc.NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return ItemRead.model_validate(item)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(_auth: AuthDep, db: DbSession, item_id: int) -> None:
    try:
        catalog_svc.soft_delete_item(db, item_id)
    except catalog_svc.NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc