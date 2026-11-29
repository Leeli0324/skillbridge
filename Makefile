PYTHON ?= python3

.PHONY: test check list sync demo clean

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests -v

check:
	PYTHONPATH=src $(PYTHON) -m skillbridge check

list:
	PYTHONPATH=src $(PYTHON) -m skillbridge list

sync:
	PYTHONPATH=src $(PYTHON) -m skillbridge sync

clean:
	PYTHONPATH=src $(PYTHON) -m skillbridge clean

# Build a throwaway demo project under /tmp and sync into it
demo:
	rm -rf /tmp/skillbridge-demo && mkdir -p /tmp/skillbridge-demo/skills
	cp -r skills/* /tmp/skillbridge-demo/skills/
	PYTHONPATH=src $(PYTHON) -m skillbridge sync --root /tmp/skillbridge-demo
	@echo "Demo project ready at /tmp/skillbridge-demo"
