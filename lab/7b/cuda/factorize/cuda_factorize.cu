// nvcc cuda_factorize.cu -o cuda_factorize  -lcrypto -lm

#include <stdio.h>
#include <stdint.h>
#include <cuda.h>
#include <openssl/bn.h>
#include <math.h>
#include <unistd.h>
#include <string.h>
#include <stdlib.h>

void options(int argc, char * argv[]);

int  block_dim = 32,  grid_dim=2;
unsigned long long int m=0;

__managed__ int found = 0;
__managed__ unsigned long long factor = 0;

void options(int argc, char * argv[])
{
    int opt;
    while ((opt = getopt(argc, argv, "m:t:b:h")) != -1) {
        switch (opt) {
            case 'm':
                m = strtoull(optarg, NULL, 10);
                break;
            case 't':
                block_dim = atoi(optarg);
                break;
            case 'b':
                grid_dim = atoi(optarg);
                break;
            case 'h':
            default:
                printf("Usage: %s [-m modulus] [-t block_dim] [-b grid_dim]\n", argv[0]);
                printf("  -m modulus     : modulo (numero) da fattorizzare, fino a 64 bit\n");
                printf("  -t block_dim   : numero di thread per blocco (default: 32)\n");
                printf("  -b grid_dim    : numero di blocchi (default: 2)\n");
                exit(1);
        }
    }

    if (m == 0) {
        fprintf(stderr, "Errore: modulo non specificato o pari a 0 (usare -m <modulo>)\n");
        exit(1);
    }
}

__global__ void find_first_factor_kernel(unsigned long long M, unsigned long long max_check)
{
   unsigned long long tid   = blockIdx.x * blockDim.x + threadIdx.x;
   unsigned long long stride = gridDim.x * blockDim.x;
// printf ("tid:%llu-gr:%d-bl:%d-stride:%llu ", tid, blockIdx.x, threadIdx.x, stride);

   for (unsigned long long i=tid*2+3; i<=max_check; i+=stride)
      {
        if (found) return;

        if (M % i == 0)
        {
           if (atomicCAS(&found, 0, 1) == 0)  factor = i;
           return;
        }
     }
}

int main( int argc, char *argv[] )
{
    options(argc, argv);
    unsigned long long max_check=(unsigned long long) sqrt(m);

    find_first_factor_kernel<<<grid_dim, block_dim>>>(m,max_check);

    cudaDeviceSynchronize();

    if (found)
        printf("m=%llu grid_dim=%d block_dim=%d dstride=%d max_check=%llu Factor=%llu time=",
               m, grid_dim, block_dim, grid_dim*block_dim, max_check, factor);
    else
        printf("m=%llu grid_dim=%d block_dim=%d dstride=%d max_check=%llu Factor=NONE time=",
               m, grid_dim, block_dim, grid_dim*block_dim, max_check);

    fflush(stdout);
    return 0;
}