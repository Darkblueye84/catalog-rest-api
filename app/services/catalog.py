from sqlalchemy import func, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Category, Item
from app.schemas import CategoryCreate, CategoryUpdate, ItemCreate, ItemUpdate


class ConflictError(Exception):
    pass


class NotFoundError(Exception):
    pass


def _dollars_to_cents(price: float) -> int:
    return int(round(price * 100))


def list_categories(
    db: Session, *, limit: int = 50, offset: int = 0, q: str | None = None
) -> tuple[list[Category], int]:
    base = db.query(Category).filter(Category.deleted_at.is_(None))
    if q:
        pattern = f"%{q}%"
        base = base.filter(or_(Category.name.ilike(pattern), Category.slug.ilike(pattern)))
    total = base.count()
    rows = base.order_by(Category.id).offset(offset).limit(limit).all()
    return rows, total


def get_category(db: Session, category_id: int) -> Category:
    cat = (
        db.query(Category)
        .filter(Category.id == category_id, Category.deleted_at.is_(None))
        .first()
    )
    if cat is None:
        raise NotFoundError("Category not found")
    return cat


def create_category(db: Session, payload: CategoryCreate) -> Category:
    cat = Category(slug=payload.slug, name=payload.name, description=payload.description)
    db.add(cat)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError("Category slug already exists") from exc
    db.refresh(cat)
    return cat


def update_category(db: Session, category_id: int, payload: CategoryUpdate) -> Category:
    cat = get_category(db, category_id)
    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(cat, key, value)
    db.commit()
    db.refresh(cat)
    return cat


def soft_delete_category(db: Session, category_id: int) -> None:
    from app.models import utcnow

    cat = get_category(db, category_id)
    active_items = (
        db.query(func.count(Item.id))
        .filter(Item.category_id == category_id, Item.deleted_at.is_(None))
        .scalar()
    )
    if active_items and active_items > 0:
        raise ConflictError("Category has active items")
    cat.deleted_at = utcnow()
    db.commit()


def list_items(
    db: Session,
    *,
    limit: int = 50,
    offset: int = 0,
    category_id: int | None = None,
    sku: str | None = None,
    q: str | None = None,
) -> tuple[list[Item], int]:
    base = db.query(Item).filter(Item.deleted_at.is_(None))
    if category_id is not None:
        base = base.filter(Item.category_id == category_id)
    if sku:
        base = base.filter(Item.sku == sku)
    if q:
        pattern = f"%{q}%"
        base = base.filter(or_(Item.name.ilike(pattern), Item.sku.ilike(pattern)))
    total = base.count()
    rows = base.order_by(Item.id).offset(offset).limit(limit).all()
    return rows, total


def get_item(db: Session, item_id: int) -> Item:
    item = db.query(Item).filter(Item.id == item_id, Item.deleted_at.is_(None)).first()
    if item is None:
        raise NotFoundError("Item not found")
    return item


def create_item(db: Session, payload: ItemCreate) -> Item:
    if payload.category_id is not None:
        get_category(db, payload.category_id)
    item = Item(
        sku=payload.sku,
        name=payload.name,
        description=payload.description,
        price_cents=_dollars_to_cents(payload.price),
        category_id=payload.category_id,
    )
    db.add(item)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError("Item SKU already exists") from exc
    db.refresh(item)
    return item


def update_item(db: Session, item_id: int, payload: ItemUpdate) -> Item:
    item = get_item(db, item_id)
    data = payload.model_dump(exclude_unset=True)
    if "price" in data and data["price"] is not None:
        data["price_cents"] = _dollars_to_cents(data.pop("price"))
    if "category_id" in data and data["category_id"] is not None:
        get_category(db, data["category_id"])
    for key, value in data.items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item


def soft_delete_item(db: Session, item_id: int) -> None:
    from app.models import utcnow

    item = get_item(db, item_id)
    item.deleted_at = utcnow()
    db.commit()