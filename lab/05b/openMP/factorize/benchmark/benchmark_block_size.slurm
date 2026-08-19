#!/bin/bash
#SBATCH --job-name=factorize_bench
#SBATCH --partition=cpu_guest
#SBATCH --nodes=1
#SBATCH --cpus-per-task=4
#SBATCH --time=24:00:00
#SBATCH --output=benchmark_%j.log

gcc -O2 omp_factorize.c -o omp_factorize -lcrypto -lm -fopenmp

cat > benchmark_results.csv << EOF
block_dim_bits,block_count,total_time_seconds,avg_time_per_block
EOF

for i in {0..3}; do
    case $i in
        0) ADDR_BIT=4 ;;
        1) ADDR_BIT=6 ;;
        2) ADDR_BIT=8 ;;
        3) ADDR_BIT=10 ;;
    esac

    BLOCK_DIM_BIT=$((34 - ADDR_BIT))
    BLOCK_COUNT=$((2 ** ADDR_BIT))

    echo "Test $((i+1))/4: block_addr_bit=$ADDR_BIT, block_dim_bit=$BLOCK_DIM_BIT, blocks=$BLOCK_COUNT"

    start_time=$(date +%s.%N)
    ./omp_factorize -m B81915BC0A2222F4B -a $ADDR_BIT -t 4
    end_time=$(date +%s.%N)

    TOTAL_TIME=$(echo "$end_time - $start_time" | bc)
    AVG_TIME=$(echo "scale=6; $TOTAL_TIME / $BLOCK_COUNT" | bc)

    echo "  Time: $TOTAL_TIME s (avg per block: $AVG_TIME s)"
    echo "$BLOCK_DIM_BIT,$BLOCK_COUNT,$TOTAL_TIME,$AVG_TIME" >> benchmark_results.csv
    echo ""
done
