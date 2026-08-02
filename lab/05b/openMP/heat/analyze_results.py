#!/usr/bin/env python3
"""
analyze_results.py - Analisi testuale risultati benchmark

Non richiede matplotlib. Genera tabelle di confronto e statistiche.
"""

import pandas as pd
import sys
from io import StringIO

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
print("=" * 120)
print("OpenMP Heat Solver - Benchmark Analysis Results")
print("=" * 120)

if len(sys.argv) > 1:
    # Leggi da file
    df = pd.read_csv(sys.argv[1])
    print(f"\n✓ Dati letti da: {sys.argv[1]}")
else:
    # Leggi da stdin
    print("\nLeggi dati da stdin...")
    data_text = sys.stdin.read()
    df = parse_data(data_text)
    print(f"✓ Dati parsati")

print(f"✓ Righe: {len(df)}")
print(f"✓ Versioni: {', '.join(df['version'].unique())}")
print(f"✓ Thread counts: {sorted(df['threads'].unique())}")
print(f"✓ Problem sizes: {sorted(df['size_nx'].unique())}")

# ============================================================================
# TABELLA PRINCIPALE - CONFRONTI
# ============================================================================

print("\n" + "=" * 140)
print("TABLE 1 - EXECUTION TIME COMPARISON")
print("=" * 140)

sizes = sorted(df['size_nx'].unique())

for size in sizes:
    print(f"\n{'Problem Size':^20} | {'Threads':^10} | {'OMP (baseline)':^18} | {'SINGLE Region':^18} | {'AFFINITY':^18}")
    print(f"{'':^20} | {'':^10} | {'Time (s) | Δ%':^18} | {'Time (s) | Δ%':^18} | {'Time (s) | Δ%':^18}")
    print("-" * 140)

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

        print(f"{size}×{size:<16} | {threads:<10} | "
              f"{omp_t:<8.3f} | {delta_single:>6.2f}% | "
              f"{single_t:<8.3f} | {delta_single:>6.2f}% | "
              f"{aff_t:<8.3f} | {delta_aff:>6.2f}%")

# ============================================================================
# TABELLA SPEEDUP
# ============================================================================

print("\n" + "=" * 140)
print("TABLE 2 - SPEEDUP vs 1-THREAD BASELINE")
print("=" * 140)

for size in sizes:
    print(f"\n{'Problem Size':^20} | {'Threads':^10} | {'OMP Speedup':^18} | {'SINGLE Speedup':^18} | {'AFFINITY Speedup':^18}")
    print("-" * 140)

    size_data = df[df['size_nx'] == size]

    for threads in sorted(size_data['threads'].unique()):
        for version in ['OMP', 'SINGLE', 'AFFINITY']:
            v_data = size_data[size_data['version'] == version]

        omp_baseline = size_data[size_data['version'] == 'OMP']['total_time_s'].iloc[0]
        omp = size_data[(size_data['version'] == 'OMP') & (size_data['threads'] == threads)]['total_time_s']
        single = size_data[(size_data['version'] == 'SINGLE') & (size_data['threads'] == threads)]['total_time_s']
        affinity = size_data[(size_data['version'] == 'AFFINITY') & (size_data['threads'] == threads)]['total_time_s']

        omp_t = omp.iloc[0] if len(omp) > 0 else 0
        single_t = single.iloc[0] if len(single) > 0 else 0
        aff_t = affinity.iloc[0] if len(affinity) > 0 else 0

        omp_speedup = omp_baseline / omp_t if omp_t > 0 else 0
        single_speedup = omp_baseline / single_t if single_t > 0 else 0
        aff_speedup = omp_baseline / aff_t if aff_t > 0 else 0

        print(f"{size}×{size:<16} | {threads:<10} | {omp_speedup:<18.3f} | {single_speedup:<18.3f} | {aff_speedup:<18.3f}")

# ============================================================================
# EFFICIENZA
# ============================================================================

print("\n" + "=" * 140)
print("TABLE 3 - PARALLEL EFFICIENCY (Speedup / Threads) - AFFINITY VERSION")
print("=" * 140)

for size in sizes:
    print(f"\n{'Problem Size':^20} | {'Threads':^10} | {'Speedup':^12} | {'Efficiency %':^15}")
    print("-" * 70)

    size_data = df[df['size_nx'] == size]
    baseline = size_data[(size_data['version'] == 'AFFINITY')]['total_time_s'].iloc[0]

    for threads in sorted(size_data['threads'].unique()):
        affinity = size_data[(size_data['version'] == 'AFFINITY') & (size_data['threads'] == threads)]['total_time_s']

        aff_t = affinity.iloc[0] if len(affinity) > 0 else 0
        speedup = baseline / aff_t if aff_t > 0 else 0
        efficiency = (speedup / threads) * 100

        print(f"{size}×{size:<16} | {threads:<10} | {speedup:<12.3f} | {efficiency:<15.1f}%")

# ============================================================================
# STATISTICHE
# ============================================================================

print("\n" + "=" * 120)
print("SUMMARY STATISTICS")
print("=" * 120)

for version in ['OMP', 'SINGLE', 'AFFINITY']:
    v_data = df[df['version'] == version]
    print(f"\n{version} Version:")
    print(f"  Mean time:  {v_data['total_time_s'].mean():.3f} s")
    print(f"  Min time:   {v_data['total_time_s'].min():.3f} s (@ {v_data.loc[v_data['total_time_s'].idxmin(), 'threads']} threads, {v_data.loc[v_data['total_time_s'].idxmin(), 'size_nx']}²)")
    print(f"  Max time:   {v_data['total_time_s'].max():.3f} s (@ {v_data.loc[v_data['total_time_s'].idxmax(), 'threads']} threads, {v_data.loc[v_data['total_time_s'].idxmax(), 'size_nx']}²)")

# ============================================================================
# CONCLUSIONI
# ============================================================================

print("\n" + "=" * 120)
print("KEY FINDINGS")
print("=" * 120)

# Best improvement
improvements = []
for size in sizes:
    size_data = df[df['size_nx'] == size]
    for threads in sorted(size_data['threads'].unique()):
        omp = size_data[(size_data['version'] == 'OMP') & (size_data['threads'] == threads)]['total_time_s'].iloc[0]
        aff = size_data[(size_data['version'] == 'AFFINITY') & (size_data['threads'] == threads)]['total_time_s'].iloc[0]
        improvement = ((omp - aff) / omp) * 100
        improvements.append((improvement, size, threads))

improvements.sort(reverse=True)

print("\n1. Best improvements (AFFINITY vs OMP):")
for imp, size, threads in improvements[:5]:
    print(f"   - {size}×{size} @ {threads:2d} threads: {imp:+6.2f}%")

print("\n2. Worst cases (AFFINITY vs OMP):")
for imp, size, threads in improvements[-5:]:
    print(f"   - {size}×{size} @ {threads:2d} threads: {imp:+6.2f}%")

# Scalability analysis
print("\n3. Scalability Analysis (AFFINITY version):")
for size in sizes:
    size_data = df[(df['size_nx'] == size) & (df['version'] == 'AFFINITY')].sort_values('threads')
    baseline = size_data['total_time_s'].iloc[0]
    speedup_16 = baseline / size_data['total_time_s'].iloc[-1]
    efficiency_16 = (speedup_16 / 16) * 100

    print(f"   {size}×{size}: Speedup@16 = {speedup_16:.2f}x, Efficiency@16 = {efficiency_16:.1f}%")

print("\n" + "=" * 120)
