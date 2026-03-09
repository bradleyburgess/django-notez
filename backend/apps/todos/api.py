from uuid import UUID

from django.db.models import Count
from django.shortcuts import get_object_or_404
from ninja import Router

from .models import TodoItem, TodoList
from .schemas import (
    TodoItemIn,
    TodoItemOut,
    TodoItemUpdate,
    TodoListIn,
    TodoListOut,
    TodoListSummaryOut,
)

router = Router(tags=["Todos"])


# --- Todo Lists ---


@router.get("/lists", response=list[TodoListSummaryOut])
def list_todo_lists(request):
    """Get all todo lists for the authenticated user."""
    qs = TodoList.objects.filter(owner=request.user).annotate(
        item_count=Count("items")
    )
    return qs


@router.post("/lists", response={201: TodoListOut})
def create_todo_list(request, payload: TodoListIn):
    """Create a new todo list."""
    todo_list = TodoList.objects.create(owner=request.user, **payload.dict())
    return 201, todo_list


@router.get("/lists/{list_id}", response=TodoListOut)
def get_todo_list(request, list_id: UUID):
    """Get a specific todo list with its items."""
    return get_object_or_404(TodoList, id=list_id, owner=request.user)


@router.patch("/lists/{list_id}", response=TodoListOut)
def update_todo_list(request, list_id: UUID, payload: TodoListIn):
    """Update a todo list."""
    todo_list = get_object_or_404(TodoList, id=list_id, owner=request.user)
    todo_list.title = payload.title
    todo_list.save()
    return todo_list


@router.delete("/lists/{list_id}", response={204: None})
def delete_todo_list(request, list_id: UUID):
    """Delete a todo list."""
    todo_list = get_object_or_404(TodoList, id=list_id, owner=request.user)
    todo_list.delete()
    return 204, None


# --- Todo Items ---


@router.post("/lists/{list_id}/items", response={201: TodoItemOut})
def create_todo_item(request, list_id: UUID, payload: TodoItemIn):
    """Add an item to a todo list."""
    todo_list = get_object_or_404(TodoList, id=list_id, owner=request.user)
    item = TodoItem.objects.create(todo_list=todo_list, **payload.dict())
    return 201, item


@router.get("/lists/{list_id}/items", response=list[TodoItemOut])
def list_todo_items(request, list_id: UUID):
    """Get all items in a todo list."""
    todo_list = get_object_or_404(TodoList, id=list_id, owner=request.user)
    return todo_list.items.all()


@router.get("/lists/{list_id}/items/{item_id}", response=TodoItemOut)
def get_todo_item(request, list_id: UUID, item_id: UUID):
    """Get a specific item from a todo list."""
    todo_list = get_object_or_404(TodoList, id=list_id, owner=request.user)
    return get_object_or_404(TodoItem, id=item_id, todo_list=todo_list)


@router.patch("/lists/{list_id}/items/{item_id}", response=TodoItemOut)
def update_todo_item(request, list_id: UUID, item_id: UUID, payload: TodoItemUpdate):
    """Update a todo item."""
    todo_list = get_object_or_404(TodoList, id=list_id, owner=request.user)
    item = get_object_or_404(TodoItem, id=item_id, todo_list=todo_list)
    for attr, value in payload.dict(exclude_unset=True).items():
        setattr(item, attr, value)
    item.save()
    return item


@router.delete("/lists/{list_id}/items/{item_id}", response={204: None})
def delete_todo_item(request, list_id: UUID, item_id: UUID):
    """Delete a todo item."""
    todo_list = get_object_or_404(TodoList, id=list_id, owner=request.user)
    item = get_object_or_404(TodoItem, id=item_id, todo_list=todo_list)
    item.delete()
    return 204, None
