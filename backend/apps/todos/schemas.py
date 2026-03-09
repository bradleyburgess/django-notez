from datetime import datetime
from uuid import UUID

from ninja import Schema


class TodoItemIn(Schema):
    title: str
    is_completed: bool = False


class TodoItemOut(Schema):
    id: UUID
    title: str
    is_completed: bool
    created_at: datetime
    updated_at: datetime


class TodoItemUpdate(Schema):
    title: str | None = None
    is_completed: bool | None = None


class TodoListIn(Schema):
    title: str


class TodoListOut(Schema):
    id: UUID
    title: str
    created_at: datetime
    updated_at: datetime
    items: list[TodoItemOut] = []


class TodoListSummaryOut(Schema):
    id: UUID
    title: str
    created_at: datetime
    updated_at: datetime
    item_count: int
