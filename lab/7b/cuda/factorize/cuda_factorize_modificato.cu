// nvcc cuda_factorize.cu -o cuda_factorize -lcrypto -lm

#include <stdio.h>
#include <stdint.h>
#include <cuda.h>
#include <openssl/bn.h>
#include <math.h>
#include <unistd.h>
#include <string.h>
#include <stdlib.h>

void options(int argc, char * argv[]);
int generate_modulus (int);   
int  modulus_bit = 64;
int  block_dim = 32,  grid_dim = 2;
unsigned long long int m = 0;

__managed__ int found = 0;
__managed__ unsigned long long factor = 0;

__device__ unsigned long long gcd(unsigned long long a, unsigned long long b) {
    while (b) {
        unsigned t = b;
        b = a % b;
        a = t;
    }
    return a;
}

__global__ void pollard_rho(unsigned long long M) {
    unsigned long long tid = blockIdx.x * blockDim.x + threadIdx.x;
    unsigned long long stride = gridDim.x * blockDim.x;

    for (unsigned long long c = tid; c < 1000000 && !found; c += stride) {
        unsigned long long x = 2, y = 2, d = 1;

        for (int iter = 0; iter < 10000 && d == 1; iter++) {
            x = x * x + c  % M;
            y = y * y + c  % M;

            unsigned long long diff = (x > y) ? (x - y) : (y - x); // abs
            d = gcd(diff, M);
        }

        if (d > 1 && d < M) {
            if (atomicCAS(&found, 0, 1) == 0)
                factor = d;
            return;
        }
    }
}

void options(int argc, char * argv[]) {
    int opt;
    while ((opt = getopt(argc, argv, "m:t:b:h")) != -1) {
        switch (opt) {
            case 'm':
                modulus_bit = atoi(optarg);
                break;
            case 't':
                block_dim = atoi(optarg);
                break;
            case 'b':
                grid_dim = atoi(optarg);
                break;
            case 'h':
            default:
                printf("Usage: %s [-m modulus_bit] [-t block_dim] [-b grid_dim]\n", argv[0]);
                printf("  -m modulus_bit : numero di bit del modulus (default: 64)\n");
                printf("  -t block_dim   : numero di thread per blocco (default: 32)\n");
                printf("  -b grid_dim    : numero di blocchi (default: 2)\n");
                exit(1);
        }
    }
}


int main( int argc, char *argv[] ) {
    options(argc, argv);
    if (!m) generate_modulus(modulus_bit);

    pollard_rho<<<grid_dim, block_dim>>>(m);

    cudaDeviceSynchronize();

    if (found) {
        printf("m=%llu grid_dim=%d block_dim=%d dstride=%d Factor=%llu\n", m, grid_dim, block_dim, grid_dim * block_dim, factor);
    }

    return 0;
}