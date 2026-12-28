SRC = app.py main main/tests

.PHONY: format lint test

# Sort imports
format:
	isort $(SRC)
	black $(SRC)

lint:
	pylint $(SRC)
	pyright $(SRC)
	pyright tests

test:
	py -m coverage run -m unittest
	py -m coverage report	