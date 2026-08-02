#!/usr/bin/env python3
"""
analyze_txt.py - Analisi benchmark senza dipendenze esterne

Pure Python, no matplotlib, no pandas
"""

import sys
from collections import defaultdict

def parse_data(text):
    """Parse dei dati"""
    data = []
    for line in text.strip().split('\n'):
        if not line.strip():
            continue
        parts = [p.strip() for p in line.split(',')]
        if len(parts) >= 7:
            try:
                data.append({
                    'version': parts[0],
                    'threads': int(parts[1]),
                    'size': int(parts[2]),
                    'time': float(parts[5]),
                    'kernel_time': float(parts[6]),
                })
            except ValueError:
                pass
    return data

# Leggi dati
if len(sys.argv) > 1:
    with open(sys.argv[1]) as f:
        data_text = f.read()
else:
    data_text = sys.stdin.read()

data = parse_data(data_text)

print("=" * 140)
print("OpenMP Heat Solver - Benchmark Analysis Results")
print("=" * 140)

print(f"\n✓ Righe parsate: {len(data)}")
versions = set(d['version'] for d in data)
threads = sorted(set(d['threads'] for d in data))
sizes = sorted(set(d['size'] for d in data))

print(f"✓ Versioni: {', '.join(sorted(versions))}")
print(f"✓ Thread counts: {threads}")
print(f"✓ Sizes: {sizes}")

# ============================================================================
# Organizza dati per query veloce
# ============================================================================

results = defaultdict(dict)
for d in data:
    key = (d['version'], d['size'], d['threads'])
    results[key] = d['time']

# ============================================================================
# TABLE 1 - TEMPO TOTALE
# ============================================================================

print("\n" + "=" * 140)
print("TABLE 1 - EXECUTION TIME COMPARISON (seconds)")
print("=" * 140)

for size in sizes:
    print(f"\n{'Size':^15} | {'Threads':^10} | {'OMP':^12} | {'Δ% SINGLE':^12} | {'SINGLE':^12} | {'Δ% AFFINITY':^12} | {'AFFINITY':^12}")
    print("-" * 140)

    for t in threads:
        omp_key = ('OMP', size, t)
        single_key = ('SINGLE', size, t)
        aff_key = ('AFFINITY', size, t)

        omp_t = results.get(omp_key, 0)
        single_t = results.get(single_key, 0)
        aff_t = results.get(aff_key, 0)

        delta_single = ((omp_t - single_t) / omp_t * 100) if omp_t > 0 else 0
        delta_aff = ((omp_t - aff_t) / omp_t * 100) if omp_t > 0 else 0

        print(f"{size}×{size:<11} | {t:<10} | {omp_t:>10.3f}s | {delta_single:>10.2f}% | "
              f"{single_t:>10.3f}s | {delta_aff:>10.2f}% | {aff_t:>10.3f}s")

# ============================================================================
# TABLE 2 - SPEEDUP
# ============================================================================

print("\n" + "=" * 120)
print("TABLE 2 - SPEEDUP vs 1-THREAD BASELINE")
print("=" * 120)

for size in sizes:
    print(f"\n{'Size':^15} | {'Threads':^10} | {'OMP':^12} | {'SINGLE':^12} | {'AFFINITY':^12}")
    print("-" * 120)

    baseline_omp = results.get(('OMP', size, 1), 1)
    baseline_single = results.get(('SINGLE', size, 1), 1)
    baseline_aff = results.get(('AFFINITY', size, 1), 1)

    for t in threads:
        omp_t = results.get(('OMP', size, t), 0)
        single_t = results.get(('SINGLE', size, t), 0)
        aff_t = results.get(('AFFINITY', size, t), 0)

        omp_speedup = baseline_omp / omp_t if omp_t > 0 else 0
        single_speedup = baseline_single / single_t if single_t > 0 else 0
        aff_speedup = baseline_aff / aff_t if aff_t > 0 else 0

        print(f"{size}×{size:<11} | {t:<10} | {omp_speedup:>10.3f}x | {single_speedup:>10.3f}x | {aff_speedup:>10.3f}x")

# ============================================================================
# TABLE 3 - EFFICIENZA (AFFINITY)
# ============================================================================

print("\n" + "=" * 90)
print("TABLE 3 - PARALLEL EFFICIENCY (AFFINITY) = Speedup / Threads")
print("=" * 90)

for size in sizes:
    print(f"\n{'Size':^15} | {'Threads':^10} | {'Speedup':^12} | {'Efficiency':^12}")
    print("-" * 90)

    baseline = results.get(('AFFINITY', size, 1), 1)

    for t in threads:
        aff_t = results.get(('AFFINITY', size, t), 0)
        speedup = baseline / aff_t if aff_t > 0 else 0
        efficiency = (speedup / t * 100) if t > 0 else 0

        print(f"{size}×{size:<11} | {t:<10} | {speedup:>10.3f}x | {efficiency:>10.1f}%")

# ============================================================================
# ANALISI MIGLIORAMENTI
# ============================================================================

print("\n" + "=" * 120)
print("IMPROVEMENTS ANALYSIS - AFFINITY vs OMP BASELINE")
print("=" * 120)

improvements = []
for size in sizes:
    for t in threads:
        omp_t = results.get(('OMP', size, t), 0)
        aff_t = results.get(('AFFINITY', size, t), 0)
        if omp_t > 0 and aff_t > 0:
            improvement = ((omp_t - aff_t) / omp_t * 100)
            improvements.append((improvement, size, t, omp_t, aff_t))

improvements.sort(reverse=True)

print("\nBest Improvements:")
for imp, size, t, omp_t, aff_t in improvements[:8]:
    print(f"  {size}×{size} @ {t:2d}T: {imp:+6.2f}% ({omp_t:.3f}s → {aff_t:.3f}s)")

print("\nWorst Cases:")
for imp, size, t, omp_t, aff_t in improvements[-8:]:
    print(f"  {size}×{size} @ {t:2d}T: {imp:+6.2f}% ({omp_t:.3f}s → {aff_t:.3f}s)")

# ============================================================================
# CONCLUSIONI
# ============================================================================

print("\n" + "=" * 120)
print("KEY FINDINGS & ANALYSIS")
print("=" * 120)

print("\n1. THREAD AFFINITY IMPACT by Problem Size:")
for size in sizes:
    improvements_for_size = [imp for imp, s, t, _, _ in improvements if s == size]
    avg_improvement = sum(improvements_for_size) / len(improvements_for_size) if improvements_for_size else 0
    max_improvement = max(improvements_for_size) if improvements_for_size else 0
    min_improvement = min(improvements_for_size) if improvements_for_size else 0

    print(f"   {size}×{size}: Avg={avg_improvement:+6.2f}%, Min={min_improvement:+6.2f}%, Max={max_improvement:+6.2f}%")

print("\n2. THREAD AFFINITY IMPACT by Thread Count:")
for t in threads:
    improvements_for_t = [imp for imp, s, threads, _, _ in improvements if threads == t]
    if improvements_for_t:
        avg_improvement = sum(improvements_for_t) / len(improvements_for_t)
        print(f"   {t:2d} threads: {avg_improvement:+6.2f}% average improvement")

print("\n3. Scaling Efficiency (AFFINITY):")
for size in sizes:
    baseline = results.get(('AFFINITY', size, 1), 1)
    time_16 = results.get(('AFFINITY', size, 16), 0)
    if time_16 > 0:
        speedup_16 = baseline / time_16
        efficiency_16 = (speedup_16 / 16) * 100
        print(f"   {size}×{size} @ 16 threads: speedup={speedup_16:.2f}x, efficiency={efficiency_16:.1f}%")

print("\n4. SINGLE REGION ANALYSIS:")
for size in sizes:
    for t in threads:
        omp_t = results.get(('OMP', size, t), 0)
        single_t = results.get(('SINGLE', size, t), 0)
        if omp_t > 0 and single_t > 0:
            delta = ((omp_t - single_t) / omp_t * 100)
            if abs(delta) > 1.0:  # Show only significant differences
                marker = "✗ WORSE" if delta < 0 else "✓ better"
                print(f"   {size}×{size} @ {t}T: {delta:+6.2f}% {marker}")

print("\n" + "=" * 120)
