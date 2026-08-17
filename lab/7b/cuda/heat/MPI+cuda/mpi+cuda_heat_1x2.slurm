#!/bin/sh
 
#< 1 node with 2 GPU  - Eseguire solo sul CLuster

#SBATCH --output=%x.%j.out
#SBATCH --partition=gpu
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=2       # processes per node
#SBATCH --gres=gpu:p100:1        # gpu per node
#SBATCH --qos=gpu
#SBATCH --cpus-per-task=1         # CPU cores per MPI process
#SBATCH --time=0-00:01:00
#SBATCH --mem=3G

module purge
module load gnu8 openmpi4 cuda
#module load gnu openmpi cuda


nvcc mpi+cuda_heat.cu -I/hpc/share/libraries/gnu8/openmpi4/4.1.8/include \
  -L/hpc/share/libraries/gnu8/openmpi4/4.1.8/lib/ -lmpi


#nvcc mpi+cuda_heat.cu -I/opt/ohpc/pub/mpi/openmpi-gnu/1.10.7/include \
#  -L/opt/ohpc/pub/mpi/openmpi-gnu/1.10.7/lib/ -lmpi

 
echo "#SLURM_JOB_NODELIST   : $SLURM_JOB_NODELIST"
echo "#CUDA_VISIBLE_DEVICES : $CUDA_VISIBLE_DEVICES"

mpirun ./a.out

cat heatmap-0.txt heatmap-1.txt > heatmap.txt
