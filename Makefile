.PHONY: install proto server client test clean fmt lint

install:
	pip install -e .[dev]

proto:
	python -m grpc_tools.protoc -I./proto --python_out=./src/generated --pyi_out=./src/generated --grpc_python_out=./src/generated ./proto/*.proto

server:
	python src/server.py

client:
	python src/client.py

gateway:
	python src/http_gateway.py

check:
	python check_versions.py

test:
	pytest

clean:
	rm -rf src/generated/*
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -name "*.pyc" -delete

fmt:
	black src/ --exclude src/generated/
	ruff --fix src/ --exclude src/generated/

lint:
	black --check src/ --exclude src/generated/
	ruff src/ --exclude src/generated/
	mypy src/ --exclude src/generated/