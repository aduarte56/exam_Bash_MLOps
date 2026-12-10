.PHONY: tests

bash:
	make bash



tests:
	pytest tests/test_collect.py && \
	pytest tests/test_preprocessed.py && \
	pytest tests/test_model.py
	make test

all: 
	make all