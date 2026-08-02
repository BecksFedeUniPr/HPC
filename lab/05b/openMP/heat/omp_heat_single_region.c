/*
omp_heat_single_region.c - Singola regione parallela

Ottimizzazione: Sposta #pragma omp parallel FUORI dal loop principale
- Riduce overhead di team creation/synchronization da 500 volte a 1 volta
- Beneficio atteso: 0.5-1.5% speedup (piccolo ma best practice)
*/

#include <stdio.h>
#include <math.h>
#include <stdlib.h>
#include <unistd.h>
#include <string.h>
#include <time.h>
#include <omp.h>

#define BILLION  1000000000L;

void options(int argc, char * argv[]) ;
void Jacobi_Iterator_CPU(float * __restrict T, float * __restrict T_new, const int NX, const int NY, int iter);
void Init_center(float * __restrict h_T, const int NX, const int NY);
void Init_left(float * __restrict h_T, const int NX, const int NY);
void Init_top(float * __restrict h_T, const int NX, const int NY);
void copy_rows(float * __restrict h_T, const int NX, const int NY);
void copy_cols(float * __restrict h_T, const int NX, const int NY);
void print_colormap(float * __restrict h_T);

int NX = 512;
int NY = 512;
int MAX_ITER = 1000;
int NT = 0;
int debug=0;

int main(int argc, char **argv) {
  int i,j,result;
  char hostname[40];

  gethostname(hostname, 40);

  double Tstart, Tstop, Tj1, Tj2;

  options(argc, argv);
  if (NT > 0)  omp_set_num_threads(NT);

  float *h_T_new = (float *)calloc(NX * NY, sizeof(float));
  float *h_T_old = (float *)calloc(NX * NY, sizeof(float));
  float *h_T_temp;

  Tj2 = 0.0;

  Tstart = omp_get_wtime();

  #pragma omp parallel private(h_T_temp) shared(h_T_old, h_T_new)
  {
    for(int iter = 0; iter < MAX_ITER; iter++) {

      #pragma omp single
      {
        h_T_temp = h_T_new;
        h_T_new = h_T_old;
        h_T_old = h_T_temp;

        Init_center(h_T_old, NX, NY);
        Init_left(h_T_old, NX, NY);
        Init_top(h_T_old, NX, NY);
        copy_rows(h_T_old, NX, NY);
        copy_cols(h_T_old, NX, NY);
      }

      Tj1 = omp_get_wtime();
      Jacobi_Iterator_CPU(h_T_old, h_T_new, NX, NY, iter);
      #pragma omp barrier
      #pragma omp single
      Tj2 += omp_get_wtime() - Tj1;

      if (debug && omp_get_thread_num() == 0) {
        result = system("clear");
        print_colormap(h_T_old);
        sleep(1);
      }
    }
  }

  Tstop = omp_get_wtime();

  fprintf(stderr, "SINGLE, %d, %d, %d, %d, %.3f, %.3f, %s\n",
          omp_get_max_threads(), NX, NY, MAX_ITER, Tstop-Tstart, Tj2, hostname);

  if (!debug) print_colormap(h_T_old);

  free(h_T_new);
  free(h_T_old);

  return 0;
}

void Jacobi_Iterator_CPU(float * __restrict T, float * __restrict T_new, const int NX, const int NY, int iter) {
  int i,j;

  #pragma omp for collapse(2) private(i,j)
  for(j=1; j<NY-1; j++) {
    for(i=1; i<NX-1; i++) {
      float T_E = T[(i+1) + NX*j];
      float T_W = T[(i-1) + NX*j];
      float T_N = T[i + NX*(j+1)];
      float T_S = T[i + NX*(j-1)];
      T_new[NX*j + i] = 0.25*(T_E + T_W + T_N + T_S);
    }
  }
}

void Init_center(float * __restrict h_T, const int NX, const int NY) {
  int i,j;
  int startx = NX/2 - NX/10;
  int endx = NX/2 + NX/10;
  int starty = NY/2 - NY/10;
  int endy = NY/2 + NY/10;
  for(j=starty; j<endy; j++)
    for(i=startx; i<endx; i++)
      h_T[NX*j + i] = 1.0;
}

void Init_left(float * __restrict h_T, const int NX, const int NY) {
  int i,j;
  int startx = 1;
  int endx = 2;
  int starty = 0;
  int endy = NY-1;
  for(i=startx; i<endx; i++)
    for(j=starty; j<endy; j++)
      h_T[NX*j + i] = 1.0;
}

void Init_top(float * __restrict h_T, const int NX, const int NY) {
  int i,j;
  int startx = 0;
  int endx = NX-1;
  for(i=startx; i<endx; i++)
    h_T[NX + i] = 1.0;
}

void copy_cols(float * __restrict h_T, const int NX, const int NY) {
  int i;
  for (i = 1; i < NY-1; ++i) {
    h_T[NX*i+0] = h_T[NX*i+NX-2];
    h_T[NX*i+NX-1] = h_T[NX*i+1];
  }
}

void copy_rows(float * __restrict h_T, const int NX, const int NY) {
  memcpy(&(h_T[NX*0]), &(h_T[NX*(NY-2)]), NX*sizeof(float));
  memcpy(&(h_T[NX*(NY-1)]), &(h_T[NX*1]), NX*sizeof(float));
}

void print_colormap(float * __restrict h_T) {
  int i,j;
  for (j=1; j<NY-1; j++) {
    for (i=1; i<NX-1; i++) {
      printf("%2.2f ",h_T[NX*j + i]);
    }
    printf("\n");
  }
}

void options(int argc, char * argv[]) {
  int i;
  while ((i = getopt(argc, argv, "t:c:r:s:hd")) != -1) {
    switch (i) {
    case 'c': NX = strtol(optarg, NULL, 10); break;
    case 'r': NY = strtol(optarg, NULL, 10); break;
    case 's': MAX_ITER = strtol(optarg, NULL, 10); break;
    case 't': NT = strtol(optarg, NULL, 10); break;
    case 'd': debug=1; break;
    case 'h': printf("\n%s [-c ncols] [-r nrows] [-s nsteps] [-t threads] [-d] [-h]\n",argv[0]); exit(1);
    default: exit(1);
    }
  }
}
