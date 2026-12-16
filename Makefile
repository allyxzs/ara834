.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara834 demo

grafico:
	./bin/ara834 grafico assets/grafico.svg

serve:
	./bin/ara834 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara834 grafico /tmp/ara834-grafico-check.svg
	diff assets/grafico.svg /tmp/ara834-grafico-check.svg
	./bin/ara834 demo > /dev/null
	./bin/ara834 checar exemplo/dados-bicicletas.json > /dev/null

clean:
	find . -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
