# library_fastapi_app
📚 Project: Library Management API: FastAPI APP

Stack + Libraries: FastAPI, SQLite3, Pydantic, PyJWT, Alembic, Aiosqlite, SQLModel
Linters: Ruff, Mypy

Steps:
1. uv sync
2. source .venv/bin/activate
3. make migrate
4. python -m backend.core.management.commands.create_superuser --email admin@localhost --password secret
5. create staff user POST /api/v1/users/
6. use api