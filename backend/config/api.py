from allauth.headless.contrib.ninja.security import jwt_token_auth
from ninja import NinjaAPI

from apps.todos.api import router as todos_router

api = NinjaAPI(
    title="Django Notez API",
    version="1.0.0",
    description="Todo list management API with JWT authentication",
    auth=jwt_token_auth,
)

api.add_router("/todos", todos_router)
