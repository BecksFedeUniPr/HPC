#include <stdio.h>

__global__ void race_atomic(int* d_out)
{
    // Usa atomicAdd direttamente su global memory
    // (atomic su shared memory non funziona su tutte le GPU)
    //atomicAdd(d_out, threadIdx.x);
    *d_out = 123;
}

int main()
{
    int h_out = 0; 
    int *d_out; 

    cudaMalloc((void**)&d_out, sizeof(int));
    cudaMemset(d_out, 0, sizeof(int));

    race_atomic<<<1, 32>>>(d_out);
    cudaDeviceSynchronize();

    cudaMemcpy(&h_out, d_out, sizeof(int), cudaMemcpyDeviceToHost);

    cudaFree(d_out);

    printf("%d\n", h_out);

    return 0;
}


