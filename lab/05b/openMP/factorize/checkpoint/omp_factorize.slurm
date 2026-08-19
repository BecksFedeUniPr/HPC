#!/bin/bash

set -x  # Print all commands
#SBATCH --partition=cpu_guest
#SBATCH --qos=cpu_guest
#SBATCH --output=%x.%j.out
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --time=0-24:00:00

#per generare un modulo da 68 bit:
#./omp_factorize -g 68

Modulus=B81915BC0A2222F4B         # 68

if [ -n "$SLURM_JOBID" ]; then
  module load gnu8
fi

gcc-16 -O2 omp_factorize_checkpoint.c -o omp_factorize_checkpoint -lcrypto  -lm  -fopenmp

THREADS=(1 2 4 8)

for t in "${THREADS[@]}"; do
  ./omp_factorize_checkpoint -m "$Modulus" -a 8 -t "$t" > "${Modulus}_t${t}.txt"
done