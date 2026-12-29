.PHONY: bash collect preprocess train tests all

bash: collect preprocess train

collect:
	bash scripts/collect.sh

preprocess:
	bash scripts/preprocessed.sh

train:
	bash scripts/train.sh


tests:
	pytest tests/test_collect.py && \
	pytest tests/test_preprocessed.py && \
	pytest tests/test_model.py
	

all: bash tests
	