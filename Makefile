.PHONY: tests
.DEFAULT_GOAL := check

check:
	mypy --follow-imports=silent src

format:
	isort src
	black src

debug:
	python -m debugpy --listen 5678 --wait-for-client -m epy_reader

dev:
	poetry install

tests:
	python -m pytest -vv

test-file:
	python -m pytest -vv $(FILE)

coverage:
	coverage run -m pytest -vv tests
	coverage html
	python -m http.server -d htmlcov

build:
	poetry build
	@echo "Build completed! Packages are in dist/ directory:"
	@ls -lh dist/

publish:
	# poetry build
	poetry publish --build

build-linux:
	@chmod +x build_linux_package.sh
	@./build_linux_package.sh
