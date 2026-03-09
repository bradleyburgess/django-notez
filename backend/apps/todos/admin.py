from django.contrib import admin

from .models import TodoItem, TodoList


class TodoItemInline(admin.TabularInline):
    model = TodoItem
    extra = 0


@admin.register(TodoList)
class TodoListAdmin(admin.ModelAdmin):
    list_display = ("title", "owner", "created_at", "updated_at")
    inlines = [TodoItemInline]


@admin.register(TodoItem)
class TodoItemAdmin(admin.ModelAdmin):
    list_display = ("title", "todo_list", "is_completed", "created_at")
