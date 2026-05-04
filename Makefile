.PHONY: check stress clean

check:
	bash scripts/run_all.sh

stress:
	bash scripts/run_stress.sh

clean:
	rm -rf certificates/generated
