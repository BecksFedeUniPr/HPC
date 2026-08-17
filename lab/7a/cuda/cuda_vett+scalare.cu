#include <stdio.h>

#define N 64

__global__ void add_gpu(float *A, float b)
{
    int idx = (blockIdx.x * blockDim.x) + threadIdx.x;
    A[idx] = A[idx] + b;
}

int main()
{
    float h_A[N];
    float b = 5.0;

    for (int i = 0; i < N; i++) {
        h_A[i] = (float)i;
    }

    float *d_A;
    size_t size = N * sizeof(float);

    cudaMalloc((void**)&d_A, size);

    cudaMemcpy(d_A, h_A, size, cudaMemcpyHostToDevice); // sposta dalla ram nella global memory

    add_gpu<<<2, 32>>>(d_A, b);

    cudaDeviceSynchronize(); // forza la cpu ad aspettare 

    cudaMemcpy(h_A, d_A, size, cudaMemcpyDeviceToHost);

    for (int i = 0; i < N; i++) {
        printf("A[%d] = %.1f\n", i, h_A[i]);
    }

    cudaFree(d_A);

    return 0;
}