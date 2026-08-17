// nvcc cuda_factorize.cu -o cuda_factorize  -lcrypto -lm

#include <stdio.h>
#include <stdint.h>
#include <cuda.h>
#include <openssl/bn.h>
#include <math.h>
#include <unistd.h>
#include <string.h>

void options(int argc, char * argv[]);
int generate_modulus (int);

int  modulus_bit=64;
int  block_dim = 32,  grid_dim=2;
unsigned long long int m=0;

__managed__ int found = 0;
__managed__ unsigned long long factor = 0;

__global__ void find_first_factor_kernel(unsigned long long M, unsigned long long max_check)
{
   unsigned long long tid.   = blockIdx.x * blockDim.x + threadIdx.x;
   unsigned long long stride = gridDim.x * blockDim.x;
// printf ("tid:%llu-gr:%d-bl:%d-stride:%llu ", tid, blockIdx.x, threadIdx.x, stride);

   for (unsigned long long i=tid*2+3; i<=max_check; i+=stride)
      {
        if (found) return; // stop immediato se gia�trovato

        if (M % i == 0)
        {
            // solo il primo thread salva il fattore
           if (atomicCAS(&found, 0, 1) == 0)  factor = i;
           return;
        }
     }
}

int main( int argc, char *argv[] )
{
    options(argc, argv);
    if (!m) generate_modulus(modulus_bit);
    unsigned long long max_check=(unsigned long long) sqrt(m);

    find_first_factor_kernel<<<grid_dim, block_dim>>>(m,max_check);

    cudaDeviceSynchronize();

    if (found)
    printf ("m=%llu grid_dim=%d block_dim=%d dstride=%d max_check=%llu Factor=%llu time=", m, grid_dim, block_dim,  grid_dim*block_dim, max_check, factor);

    return 0;
}