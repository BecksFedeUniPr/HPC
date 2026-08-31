#!/bin/sh
 
#SBATCH --output=%x.%j.out
#SBATCH --partition=gpu
#SBATCH --qos=gpu
#SBATCH --gres=gpu:p100:1
#SBATCH --mem=4G
#SBATCH --time=0-00:01:00

if command -v module
then
  module purge
  module load cuda

#stampa il nome del nodo assegnato e argomenti
echo "#SLURM_JOB_NODELIST   : $SLURM_JOB_NODELIST"
echo "#CUDA_VISIBLE_DEVICES : $CUDA_VISIBLE_DEVICES"

fi

nvcc -O2  cuda_heat.cu -o cuda_heat

./cuda_heat -x 32 -y 32  -c 2048 -r 256  -s  1000 1> heatmap.txt  2> cuda_heat.csv
./cuda_heat -x 32 -y 32  -c 1024 -r 512  -s  1000 1> heatmap.txt  2> cuda_heat.csv
./cuda_heat -x 32 -y 32  -c 1024 -r 1024  -s 1000 1> heatmap.txt  2> cuda_heat.csv
./cuda_heat -x 32 -y 32  -c 2048 -r 2048  -s 1000 1> heatmap.txt  2> cuda_heat.csv