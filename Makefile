.PHONY: install run test clean
install: ; pip install -r requirements.txt
run: ; python -m pipeline.run
test: ; python -m pytest -q
clean: ; rm -rf data/raw data/warehouse.duckdb
