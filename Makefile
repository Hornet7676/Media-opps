run:
	python -m src.main

docker:
	docker build -t journopulse-24h .

docker-run:
	docker run --rm --env-file .env -v $$(pwd)/output:/app/output journopulse-24h
