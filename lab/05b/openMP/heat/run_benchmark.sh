#!/bin/bash

###############################################################################
# run_benchmark.sh - Esegue benchmark su tutte le versioni e configurazioni
###############################################################################

OUTPUT_CSV="${1:-.}/benchmark_results.csv"
SIZES="${2:-1024 2048 4096}"
THREADS="${3:-1 2 4 8 16}"
ITERATIONS="${4:-500}"

# Crea directory se necessaria
mkdir -p "$(dirname "$OUTPUT_CSV")"

# Header del CSV
echo "version,threads,size_nx,size_ny,iterations,total_time_s,kernel_time_s,hostname" > "$OUTPUT_CSV"

PROGRAMS=("./omp_heat" "./omp_heat_single_region" "./omp_heat_affinity")
TOTAL_RUNS=$((${#PROGRAMS[@]} * $(echo $SIZES | wc -w) * $(echo $THREADS | wc -w)))
CURRENT_RUN=0

for PROG in "${PROGRAMS[@]}"; do
  PROG_NAME=$(basename "$PROG")

  for SIZE in $SIZES; do
    for T in $THREADS; do
      CURRENT_RUN=$((CURRENT_RUN + 1))

      # Mostra progresso
      printf "\r[%2d/%d] %-25s %4dx%4d threads=%2d..." \
        "$CURRENT_RUN" "$TOTAL_RUNS" "$PROG_NAME" "$SIZE" "$SIZE" "$T"

      # Esegui il programma e cattura output stderr
      OUTPUT=$("$PROG" -t "$T" -c "$SIZE" -r "$SIZE" -s "$ITERATIONS" 2>&1 >/dev/null)

      # Estrai le info (formato: "version, threads, NX, NY, ITER, total_time, kernel_time, hostname")
      if [[ "$OUTPUT" =~ ^[A-Z]+,.*$ ]]; then
        echo "$OUTPUT" >> "$OUTPUT_CSV"
      fi
    done
  done
done

echo ""
echo "✓ Benchmark completato"
echo "  Risultati: $OUTPUT_CSV"
echo "  Run totali: $TOTAL_RUNS"
