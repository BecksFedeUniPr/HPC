#!/bin/bash

#SBATCH --partition=cpu_guest
#SBATCH --qos=cpu_guest
#SBATCH --output=%x.%j.out
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --time=0-03:00:00

# Single core benchmark for Factorize
# Testa blocchi di dimensione crescente per stimare il massimo elaborabile in 24 ore

Modulus=B81915BC0A2222F4B  # 68 bit

if [ -n "$SLURM_JOBID" ]; then
  module load gnu8
fi

# Compila
gcc-16 -O2 omp_factorize.c -o omp_factorize -lcrypto -lm -fopenmp

# Output file
RESULTS="benchmark_results.csv"
echo "address_bits,block_size_bit,time_sec,ops_approx" > $RESULTS


for addr_bit in 4 6 8 10 12 14 16 18 20 22 24; do
  block_dim_bit=$((34 - addr_bit))

  # Stima numero operazioni (2^block_dim_bit candidati)
  ops_approx=$((2 ** block_dim_bit))

  # Skip se il blocco è troppo piccolo
  if [ $block_dim_bit -lt 0 ]; then
    continue
  fi
  
  ./omp_factorize -m "$Modulus" -a "$addr_bit" -t 1 > /dev/null 2>&1
done