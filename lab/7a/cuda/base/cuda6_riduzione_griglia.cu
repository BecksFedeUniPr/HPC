#define DESCRIZIONE   "  \n\
Si vuole calcolare nella variabile c la riduzione somma di un array a[N]  \n\
utilizzando la memomria shared di blocchi da 32 thread (Grid_size = N/32) \n\
L'array a viene copiato sul Device; il Kernel copia l'array dalla memoria \n\
 globale a_d alla memoria shared a_s e ogni blocco esegue la riduzione somma. \n\
Il risultato di ogni blocco si trova nel primo elemento  ( a_s[0] )     \n\
Occorre fare una riduzione di secondo livello tra a_s[0] di ogni blocco  \n\
Possiamo eseguire una somma atomica:       atomicAdd (&c,a_s[0]);       \n\
 oppure  gestire una sezione critica:                                   \n\
 atomicCAS(&lock, 0, 1)); <sez. critica>   atomicExch(&lock, 0);      \n\
 Quale e' piu' veloce?                                                \n\n"

#include<stdio.h>

#define N 16777216
#define BSIZE 1024

float __managed__ c1=0;  // per atomicAdd
float __managed__ c2=0;  // per lock manuale
int __device__ lock=0;

// Versione 1: atomicAdd
__global__ void sum_atomicAdd(float *a_d) {
  __shared__ float a_s[BSIZE];
  a_s[threadIdx.x] = a_d[threadIdx.x + blockIdx.x*blockDim.x];
  
  int i = BSIZE/2;
  __syncthreads();
  while (i != 0) {
    if (threadIdx.x < i)
      a_s[threadIdx.x] += a_s[threadIdx.x + i];
    __syncthreads();
    i /= 2;
  }
  if (threadIdx.x == 0)
    atomicAdd(&c1, a_s[0]);
}

// Versione 2: lock manuale
__global__ void sum_lock(float *a_d) {
  __shared__ float a_s[BSIZE];
  a_s[threadIdx.x] = a_d[threadIdx.x + blockIdx.x*blockDim.x];
  
  int i = BSIZE/2;
  __syncthreads();
  while (i != 0) {
    if (threadIdx.x < i)
      a_s[threadIdx.x] += a_s[threadIdx.x + i];
    __syncthreads();
    i /= 2;
  }
  if (threadIdx.x == 0) {
    do {} while(atomicCAS(&lock, 0, 1));
    c2 += a_s[0];
    __threadfence();
    atomicExch(&lock, 0);
  }
}

void benchmark_and_save(float *a_d, int GSIZE, int array_size) {
  cudaEvent_t start, stop;
  float ms1, ms2;
  cudaEventCreate(&start);
  cudaEventCreate(&stop);
  
  // Test 1: atomicAdd
  c1 = 0;
  cudaEventRecord(start);
  sum_atomicAdd<<<GSIZE, BSIZE>>>(a_d);
  cudaEventRecord(stop);
  cudaEventSynchronize(stop);
  cudaEventElapsedTime(&ms1, start, stop);
  
  // Test 2: lock manuale
  c2 = 0;
  cudaEventRecord(start);
  sum_lock<<<GSIZE, BSIZE>>>(a_d);
  cudaEventRecord(stop);
  cudaEventSynchronize(stop);
  cudaEventElapsedTime(&ms2, start, stop);
  
  // Scrivi su file
  FILE *f = fopen("benchmark_results.txt", "w");
  fprintf(f, "N=%d, GSIZE=%d, BSIZE=%d\n", array_size, GSIZE, BSIZE);
  fprintf(f, "atomicAdd:  %.3f ms (c=%.0f)\n", ms1, c1);
  fprintf(f, "lock:       %.3f ms (c=%.0f)\n", ms2, c2);
  fprintf(f, "Speedup:    %.2fx\n", ms2/ms1);
  fclose(f);
  
  printf("Risultati salvati in benchmark_results.txt\n");
  
  cudaEventDestroy(start);
  cudaEventDestroy(stop);
}


int main() {
  float a[N];
  float *a_d;
  
  for (int i=0; i<N; i++) a[i]=1.0;
  cudaMalloc((void**)&a_d, N * sizeof(float));
  cudaMemcpy(a_d, a, sizeof(float)*N, cudaMemcpyHostToDevice);
  
  int GSIZE = N / BSIZE;

  benchmark_and_save(a_d, GSIZE, N/BSIZE * BSIZE);
  cudaFree(a_d);
  
  return 0;
}

