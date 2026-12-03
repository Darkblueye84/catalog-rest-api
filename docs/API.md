# API reference

Base URL: `http://localhost:8000`  
Versioned resources: `/api/v1`

## Headers

| Header | Required | Description |
|--------|----------|-------------|
| `X-API-Key` | When `REQUIRE_AUTH=true` | API key |
| `Content-Type` | For JSON bodies | `application/json` |

## Categories

### Create

`POST /api/v1/categories`

```json
{
  "slug": "networking",
  "name": "Networking",
  "description": "Optional"
}
```

**201** — category object. **409** if `slug` exists.

### List

`GET /api/v1/categories?limit=50&offset=0&q=net`

```json
{
  "categories": [...],
  "total": 1,
  "limit": 50,
  "offset": 0
}
```

### Partial update

`PATCH /api/v1/categories/{id}`

```json
{ "name": "New name" }
```

### Delete

`DELETE /api/v1/categories/{id}` — soft delete (**204**). **409** if category still has active items.

## Items

### Create

`POST /api/v1/items`

```json
{
  "sku": "NET-RTR-100",
  "name": "Edge Router",
  "description": "Optional",
  "price": 120.50,
  "category_id": 1
}
```

`price` is in currency units (stored as cents).

### List

`GET /api/v1/items?category_id=1&sku=NET-RTR-100&q=router`

Paginated response with `items`, `total`, `limit`, `offset`.

### Partial update

`PATCH /api/v1/items/{id}`

```json
{ "price": 99.99, "name": "Renamed" }
```

### Delete

`DELETE /api/v1/items/{id}` — soft delete (**204**).

## Errors

| Status | Meaning |
|--------|---------|
| 401 | Missing or invalid API key |
| 404 | Resource not found or soft-deleted |
| 409 | Unique constraint / business conflict |
| 422 | Validation error |
| 503 | `/ready` when database unavailable |