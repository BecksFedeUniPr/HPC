#!/usr/bin/env python3
"""
quick_analysis.py - Quick analysis script per i dati benchmark

Uso:
  python3 quick_analysis.py < data.txt

oppure copia/incolla i dati e leggi da stdin
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import pandas as pd
import numpy as np
from io import StringIO
import sys

COLORS = {
    'OMP': '#1f77b4',
    'SINGLE': '#ff7f0e',
    'AFFINITY': '#2ca02c'
}

LABELS = {
    'OMP': 'Baseline (Original)',
    'SINGLE': 'Single Region',
    'AFFINITY': 'With Affinity'
}

# Parse dati dal formato: VERSION, THREADS, NX, NY, ITER, TOTAL_TIME, KERNEL_TIME, HOSTNAME
def parse_data(text):
    """Parse dei dati dal formato testo"""
    lines = [l.strip() for l in text.strip().split('\n') if l.strip()]

    data = []
    for line in lines:
        parts = [p.strip() for p in line.split(',')]
        if len(parts) >= 7:
            try:
                data.append({
                    'version': parts[0],
                    'threads': int(parts[1]),
                    'size_nx': int(parts[2]),
                    'size_ny': int(parts[3]),
                    'iterations': int(parts[4]),
                    'total_time_s': float(parts[5]),
                    'kernel_time_s': float(parts[6]),
                })
            except ValueError:
                pass

    return pd.DataFrame(data)

# Leggi dati
print("Leggi dati da stdin (incolla i dati e premi Ctrl+D quando finito):")
data_text = sys.stdin.read()

df = parse_data(data_text)
print(f"✓ Dati parsati: {len(df)} righe")
print(f"✓ Versioni: {df['version'].unique()}")
print(f"✓ Thread counts: {sorted(df['threads'].unique())}")
print(f"✓ Problem sizes: {sorted(df['size_nx'].unique())}")

# Crea figura
fig, axes = plt.subplots(2, 3, figsize=(16, 10))
fig.suptitle('OpenMP Heat Solver - Benchmark Results\n(Baseline vs Single Region vs Affinity)',
             fontsize=14, fontweight='bold')

sizes = sorted(df['size_nx'].unique())
markers = {'OMP': 'o', 'SINGLE': 's', 'AFFINITY': '^'}

# Plot 1-3: Tempo totale per ogni problema
for idx, size in enumerate(sizes):
    ax = axes[0, idx]
    size_data = df[df['size_nx'] == size]

    ax.set_title(f'Problem {size}×{size}', fontweight='bold')
    ax.set_xlabel('Threads')
    ax.set_ylabel('Total Time (s)')
    ax.grid(True, alpha=0.3)

    for version in ['OMP', 'SINGLE', 'AFFINITY']:
        v_data = size_data[size_data['version'] == version].sort_values('threads')
        if len(v_data) > 0:
            ax.plot(v_data['threads'], v_data['total_time_s'],
                   marker=markers[version], color=COLORS[version],
                   label=LABELS[version], linewidth=2)

    ax.legend(loc='best')
    ax.set_xticks([1, 2, 4, 8, 16])

# Plot 4-6: Speedup per ogni problema
for idx, size in enumerate(sizes):
    ax = axes[1, idx]
    size_data = df[df['size_nx'] == size]

    ax.set_title(f'Speedup - {size}×{size}', fontweight='bold')
    ax.set_xlabel('Threads')
    ax.set_ylabel('Speedup (vs 1 thread)')
    ax.grid(True, alpha=0.3)

    for version in ['OMP', 'SINGLE', 'AFFINITY']:
        v_data = size_data[size_data['version'] == version].sort_values('threads')
        if len(v_data) > 0:
            baseline_time = v_data['total_time_s'].iloc[0]
            speedup = baseline_time / v_data['total_time_s']
            ax.plot(v_data['threads'], speedup,
                   marker=markers[version], color=COLORS[version],
                   label=LABELS[version], linewidth=2)

    # Linea ideale
    ax.plot([1, 16], [1, 16], 'r--', alpha=0.5, linewidth=1.5, label='Ideal')

    ax.legend(loc='best')
    ax.set_xticks([1, 2, 4, 8, 16])
    ax.set_xlim(0.5, 16.5)

plt.tight_layout()
plt.savefig('benchmark_analysis.png', dpi=150, bbox_inches='tight')
print("\n✓ Grafico salvato: benchmark_analysis.png")

# Stampa tabella comparativa
print("\n" + "="*110)
print("COMPARISON TABLE - Improvement vs Baseline (OMP)")
print("="*110)

for size in sizes:
    print(f"\n{'Problem':<15} | {'Threads':<8} | {'OMP (s)':<12} | {'SINGLE (s)':<12} | {'AFFINITY (s)':<12} | {'ΔSINGLE %':<12} | {'ΔAFFINITY %':<12}")
    print("-"*110)

    size_data = df[df['size_nx'] == size]

    for threads in sorted(size_data['threads'].unique()):
        omp = size_data[(size_data['version'] == 'OMP') & (size_data['threads'] == threads)]['total_time_s']
        single = size_data[(size_data['version'] == 'SINGLE') & (size_data['threads'] == threads)]['total_time_s']
        affinity = size_data[(size_data['version'] == 'AFFINITY') & (size_data['threads'] == threads)]['total_time_s']

        omp_t = omp.iloc[0] if len(omp) > 0 else 0
        single_t = single.iloc[0] if len(single) > 0 else 0
        aff_t = affinity.iloc[0] if len(affinity) > 0 else 0

        delta_single = ((omp_t - single_t) / omp_t * 100) if omp_t > 0 else 0
        delta_aff = ((omp_t - aff_t) / omp_t * 100) if omp_t > 0 else 0

        print(f"{size}×{size:<11} | {threads:<8} | {omp_t:<12.3f} | {single_t:<12.3f} | {aff_t:<12.3f} | {delta_single:+12.2f}% | {delta_aff:+12.2f}%")

print("\n✓ Analysis completata!")
