#!/usr/bin/env python3
"""
analyze_benchmark.py - Analizza e visualizza risultati benchmark Heat Solver

Legge i dati dal formato:
version, threads, size_nx, size_ny, iterations, total_time_s, kernel_time_s, hostname

E genera grafici di confronto tra:
- omp_heat (BASE - baseline originale)
- omp_heat_single_region (SINGLE - singola regione parallela)
- omp_heat_affinity (AFFINITY - con thread affinity)
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import pandas as pd
import numpy as np
from io import StringIO
import sys

# Colori per le versioni
COLORS = {
    'OMP': '#1f77b4',      # blue
    'SINGLE': '#ff7f0e',   # orange
    'AFFINITY': '#2ca02c'  # green
}

LABELS = {
    'OMP': 'Baseline (original)',
    'SINGLE': 'Single Region',
    'AFFINITY': 'With Affinity'
}

# ============================================================================
# 1. LEGGI DATI
# ============================================================================

def read_data(csv_file="results/benchmark/benchmark_results.csv"):
    """Legge il CSV dei risultati"""
    col_names = ['version', 'threads', 'size_nx', 'size_ny', 'iterations', 'total_time_s', 'kernel_time_s', 'hostname']
    try:
        # Prova con header
        df = pd.read_csv(csv_file)
        # Se legge male (righe parse come colonne), rilancia
        if 'version' not in df.columns and len(df.columns) > 1:
            df = pd.read_csv(csv_file, names=col_names, skipinitialspace=True)
        print(f"✓ Dati letti da {csv_file}")
        print(f"  Shape: {df.shape}")
        print(f"  Colonne: {list(df.columns)}")
        return df
    except FileNotFoundError:
        print(f"✗ File non trovato: {csv_file}")
        sys.exit(1)

# ============================================================================
# 2. ELABORA DATI
# ============================================================================

def process_data(df):
    """Elabora i dati per i grafici"""
    results = {}

    for size in [1024, 2048, 4096]:
        size_data = df[df['size_nx'] == size].copy()
        results[size] = {}

        for version in ['OMP', 'SINGLE', 'AFFINITY']:
            version_data = size_data[size_data['version'] == version].copy()
            version_data = version_data.sort_values('threads')

            if len(version_data) > 0:
                results[size][version] = {
                    'threads': version_data['threads'].values,
                    'total_time': version_data['total_time_s'].values,
                    'kernel_time': version_data['kernel_time_s'].values,
                }

    return results

# ============================================================================
# 3. CALCOLA SPEEDUP E IMPROVEMENT
# ============================================================================

def calculate_speedup_and_improvement(results):
    """Calcola speedup e improvement % per ogni versione"""
    speedups = {}
    improvements = {}

    for size in [1024, 2048, 4096]:
        speedups[size] = {}
        improvements[size] = {}

        for version in ['OMP', 'SINGLE', 'AFFINITY']:
            if version in results[size]:
                data = results[size][version]
                threads = data['threads']
                times = data['total_time']

                # Speedup: baseline (1 thread) / tempo
                speedup = times[0] / times
                speedups[size][version] = speedup

                # Improvement % rispetto a OMP baseline
                if version != 'OMP':
                    omp_times = results[size]['OMP']['total_time']
                    improvement_pct = ((omp_times - times) / omp_times) * 100
                    improvements[size][version] = improvement_pct

    return speedups, improvements

# ============================================================================
# 4. GENERA GRAFICI
# ============================================================================

def create_plots(results, speedups, improvements):
    """Crea una figura con 4 subplot per analisi completa"""

    fig = plt.figure(figsize=(16, 12))
    fig.suptitle('OpenMP Heat Solver - Benchmark Analysis (Federico Becchi - 02/08/26)',
                 fontsize=16, fontweight='bold')

    sizes = [1024, 2048, 4096]
    markers = {'OMP': 'o', 'SINGLE': 's', 'AFFINITY': '^'}

    # ========================================================================
    # Subplot 1: TEMPO TOTALE (scala log)
    # ========================================================================
    ax1 = plt.subplot(2, 3, 1)
    ax1.set_title('Total Time (Log Scale)', fontweight='bold')
    ax1.set_xlabel('Threads')
    ax1.set_ylabel('Time (seconds)')
    ax1.set_yscale('log')
    ax1.grid(True, alpha=0.3)

    for version in ['OMP', 'SINGLE', 'AFFINITY']:
        for size in sizes:
            if version in results[size]:
                data = results[size][version]
                threads = data['threads']
                times = data['total_time']
                label = f"{LABELS[version]} {size}²" if size == 1024 else None
                ax1.plot(threads, times, marker=markers[version],
                        color=COLORS[version], linestyle='-',
                        label=label, alpha=0.7)

    # Legenda con patch uniqui per versione
    patches = [mpatches.Patch(color=COLORS[v], label=LABELS[v]) for v in ['OMP', 'SINGLE', 'AFFINITY']]
    ax1.legend(handles=patches, loc='best')

    # ========================================================================
    # Subplot 2: SPEEDUP vs BASELINE
    # ========================================================================
    ax2 = plt.subplot(2, 3, 2)
    ax2.set_title('Speedup vs 1-Thread Baseline', fontweight='bold')
    ax2.set_xlabel('Threads')
    ax2.set_ylabel('Speedup')
    ax2.grid(True, alpha=0.3)

    for version in ['OMP', 'SINGLE', 'AFFINITY']:
        for i, size in enumerate(sizes):
            if version in speedups[size]:
                threads = results[size][version]['threads']
                speedup = speedups[size][version]
                ax2.plot(threads, speedup, marker=markers[version],
                        color=COLORS[version], linestyle='-', alpha=0.7)

    # Linea ideale
    ax2.plot([1, 16], [1, 16], 'r--', label='Ideal', linewidth=2)
    ax2.set_xlim(0, 17)
    ax2.legend(loc='best')

    # ========================================================================
    # Subplot 3-5: TEMPO PER OGNI PROBLEMA
    # ========================================================================
    for idx, size in enumerate(sizes):
        ax = plt.subplot(2, 3, idx + 3)
        ax.set_title(f'Problem {size}×{size}', fontweight='bold')
        ax.set_xlabel('Threads')
        ax.set_ylabel('Total Time (s)')
        ax.grid(True, alpha=0.3)

        for version in ['OMP', 'SINGLE', 'AFFINITY']:
            if version in results[size]:
                data = results[size][version]
                threads = data['threads']
                times = data['total_time']
                ax.plot(threads, times, marker=markers[version],
                       color=COLORS[version], label=LABELS[version],
                       linestyle='-', linewidth=2)

        ax.legend(loc='best')
        ax.set_xticks([1, 2, 4, 8, 16])

    plt.tight_layout()
    plt.savefig('omp_heat_benchmark_analysis.png', dpi=150, bbox_inches='tight')
    print("\n✓ Grafico salvato: omp_heat_benchmark_analysis.png")

# ============================================================================
# 5. GENERA TABELLA CONFRONTI
# ============================================================================

def print_comparison_table(results, speedups, improvements):
    """Stampa tabella di confronto in formato testo"""

    print("\n" + "="*100)
    print("COMPARISON TABLE - SPEEDUP vs 1-THREAD BASELINE")
    print("="*100)

    for size in [1024, 2048, 4096]:
        print(f"\n{'Problem Size':^20} | {'Threads':^10} | {'Baseline':^12} | {'SingleRegion':^15} | {'Affinity':^12}")
        print(f"{'':^20} | {'':^10} | {'Speedup':^12} | {'Speedup / Δ%':^15} | {'Speedup / Δ%':^12}")
        print("-" * 100)

        threads = results[size]['OMP']['threads']

        for i, t in enumerate(threads):
            omp_speedup = speedups[size]['OMP'][i]

            sr_speedup = speedups[size]['SINGLE'][i] if 'SINGLE' in speedups[size] else 0
            sr_improvement = improvements[size]['SINGLE'][i] if 'SINGLE' in improvements[size] else 0

            aff_speedup = speedups[size]['AFFINITY'][i] if 'AFFINITY' in speedups[size] else 0
            aff_improvement = improvements[size]['AFFINITY'][i] if 'AFFINITY' in improvements[size] else 0

            print(f"{size}×{size:^16} | {t:^10} | {omp_speedup:^12.3f} | "
                  f"{sr_speedup:.3f} ({sr_improvement:+6.2f}%) | {aff_speedup:.3f} ({aff_improvement:+6.2f}%)")

# ============================================================================
# 6. MAIN
# ============================================================================

if __name__ == '__main__':
    print("OpenMP Heat Solver - Benchmark Analysis")
    print("=" * 100)

    # Leggi dati
    csv_file = "results/benchmark/benchmark_results.csv"
    df = read_data(csv_file)

    # Elabora dati
    results = process_data(df)

    # Calcola speedup e improvement
    speedups, improvements = calculate_speedup_and_improvement(results)

    # Stampa tabella
    print_comparison_table(results, speedups, improvements)

    # Crea grafici
    print("\n" + "=" * 100)
    print("Generazione grafici...")
    create_plots(results, speedups, improvements)

    print("\n✓ Analisi completata!")
    print("\nFile generati:")
    print("  - omp_heat_benchmark_analysis.png")
    print("  - risultati.txt (tabella)")
