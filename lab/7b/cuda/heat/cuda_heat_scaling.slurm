#!/bin/sh
 
#SBATCH --output=%x.%j.out
#SBATCH --partition=gpu
#SBATCH --qos=gpu
#SBATCH --gres=gpu:p100:1
#SBATCH --mem=4G
#SBATCH --time=0-00:10:00

if command -v module 
then
  module purge
  module load  cuda

#stampa il nome del nodo assegnato e argomenti
echo "#SLURM_JOB_NODELIST   : $SLURM_JOB_NODELIST"
echo "#CUDA_VISIBLE_DEVICES : $CUDA_VISIBLE_DEVICES"
fi

nvcc -O2  cuda_heat.cu -o cuda_heat

for DIM in  2048  4096  8192
do
 for BSIZE in 4  8 16 32
  do 
    ./cuda_heat -x $BSIZE -y $BSIZE  -c $DIM -r $DIM  -s 1000 1> /dev/null
  done
done   2> cuda_heat_scaling.csv 