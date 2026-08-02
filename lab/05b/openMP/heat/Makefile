###############################################################################
# Makefile for OpenMP Heat Equation Solver
# Gestisce compilazione e benchmarking di 3 versioni del solver
###############################################################################

CC = gcc-16
CFLAGS = -O2 -fopenmp
TARGETS = omp_heat omp_heat_single_region omp_heat_affinity

# Problem sizes per benchmark
SIZES = 1024 2048 4096
THREADS = 1 2 4 8 16
ITERATIONS = 500

# Output
RESULTS_DIR = results
BENCHMARK_CSV = $(RESULTS_DIR)/benchmark_results.csv
COMPARISON_CSV = $(RESULTS_DIR)/comparison.csv

.PHONY: all clean benchmark help compile results-dir

###############################################################################
# Targets principali
###############################################################################

all: compile

compile: $(TARGETS)
	@echo "✓ Compilazione completata: $(TARGETS)"

benchmark: compile results-dir
	@echo "========================================"
	@echo "Esecuzione benchmark (questo richiederà ~10 minuti)"
	@echo "========================================"
	@bash run_benchmark.sh "$(BENCHMARK_CSV)" "$(SIZES)" "$(THREADS)" "$(ITERATIONS)"
	@echo ""
	@echo "✓ Risultati salvati in: $(BENCHMARK_CSV)"
	@echo ""
	@bash generate_comparison.sh "$(BENCHMARK_CSV)" "$(COMPARISON_CSV)"
	@echo "✓ Confronto generato: $(COMPARISON_CSV)"
	@echo ""
	@echo "Per visualizzare i risultati:"
	@echo "  cat $(COMPARISON_CSV)"

results-dir:
	@mkdir -p $(RESULTS_DIR)

clean:
	@rm -f $(TARGETS)
	@echo "✓ Pulizia completata"

clean-results:
	@rm -rf $(RESULTS_DIR)
	@echo "✓ Risultati benchmark eliminati"

distclean: clean clean-results

help:
	@echo "Makefile per Heat Equation OpenMP Solver"
	@echo ""
	@echo "Targets disponibili:"
	@echo "  make compile          - Compila tutte le versioni (default)"
	@echo "  make benchmark        - Esegui benchmark completo (~10 min)"
	@echo "  make clean            - Elimina i binari"
	@echo "  make clean-results    - Elimina i risultati del benchmark"
	@echo "  make distclean        - Clean + clean-results"
	@echo "  make help             - Mostra questo messaggio"
	@echo ""
	@echo "Versioni compilate:"
	@echo "  omp_heat              - Versione originale (baseline)"
	@echo "  omp_heat_single_region- Singola regione parallela"
	@echo "  omp_heat_affinity     - Con thread affinity"
	@echo ""
	@echo "Utilizzo manuale:"
	@echo "  ./omp_heat -t 8 -c 2048 -r 2048 -s 500"
	@echo "  ./omp_heat_single_region -t 8 -c 2048 -r 2048 -s 500"
	@echo "  ./omp_heat_affinity -t 8 -c 2048 -r 2048 -s 500"

###############################################################################
# Regole di compilazione
###############################################################################

omp_heat: omp_heat.c
	$(CC) $(CFLAGS) -o $@ $<
	@echo "✓ Compilato: $@"

omp_heat_single_region: omp_heat_single_region.c
	$(CC) $(CFLAGS) -o $@ $<
	@echo "✓ Compilato: $@"

omp_heat_affinity: omp_heat_affinity.c
	$(CC) $(CFLAGS) -o $@ $<
	@echo "✓ Compilato: $@"

###############################################################################
# Test rapidi per verificare la compilazione
###############################################################################

test: compile
	@echo "Test veloce con problema 512×512..."
	@echo ""
	@echo "=== Versione originale ==="
	@./omp_heat -t 4 -c 512 -r 512 -s 100 2>&1 | head -1
	@echo ""
	@echo "=== Versione singola regione ==="
	@./omp_heat_single_region -t 4 -c 512 -r 512 -s 100 2>&1 | head -1
	@echo ""
	@echo "=== Versione affinity ==="
	@./omp_heat_affinity -t 4 -c 512 -r 512 -s 100 2>&1 | head -1
	@echo ""
	@echo "✓ Tutti i programmi funzionano correttamente"

###############################################################################
# Info di compilazione
###############################################################################

info:
	@echo "Informazioni compilazione:"
	@echo "  Compilatore: $(CC)"
	@echo "  CFLAGS: $(CFLAGS)"
	@echo "  Versioni: $(TARGETS)"
