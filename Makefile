# Команда для создания новых файлов миграции (запуск: make migrate-create name=init_users)
migrate-create:
	alembic revision --autogenerate -m $(name)

# Накатить все миграции (запуск: make migrate-up)
migrate-up:
	alembic upgrade head

# Откатить последнюю миграцию (запуск: make migrate-down)
migrate-down:
	alembic downgrade -1
