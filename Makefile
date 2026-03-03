sync:
	uv sync

# install project with sqlite3
install:
	cat example.env > .env
	make sync


.PHONY: makemigration
makemigration:
	@if [ -z "$(msg)" ]; then \
		echo "❌ Please provide a commit message"; \
		exit 1; \
	else \
		alembic revision --autogenerate -m "$(msg)"; \
	fi


.PHONY: migrate
migrate:
	alembic upgrade head


ruff-cf:
	clear && ruff check . --fix && ruff format .

ruff-c:
	clear && ruff check . && ruff format --check .