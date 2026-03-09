from django.conf import settings
from django.db import models

from apps.common.models import BaseModel


class TodoList(BaseModel):
    title = models.CharField(max_length=255)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="todo_lists",
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class TodoItem(BaseModel):
    todo_list = models.ForeignKey(
        TodoList,
        on_delete=models.CASCADE,
        related_name="items",
    )
    title = models.CharField(max_length=255)
    is_completed = models.BooleanField(default=False)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return self.title
