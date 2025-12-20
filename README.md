# mentor_workshop
Репозиторий для курса Семинар наставника

Для локального запуска todo-сервиса необходимо:
1) docker build -t todo-service .
2) docker run -d -p 8000:80 -v todo_data:/app/data --name todo_app todo-service

После этого можно будет пользоваться API, например, через http://localhost:8000/docs
