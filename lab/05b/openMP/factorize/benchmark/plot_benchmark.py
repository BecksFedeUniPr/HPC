#!/usr/bin/env python3

import csv
import matplotlib.pyplot as plt
import sys

# Leggi CSV
data = {'block_bits': [], 'time': [], 'ops': []}

try:
    with open('benchmark_results.csv', 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                data['block_bits'].append(int(row['block_size_bit']))
                data['time'].append(float(row['time_sec']))
                data['ops'].append(int(row['ops_approx']))
            except ValueError:
                pass
except FileNotFoundError:
    print("Error: benchmark_results.csv not found")
    sys.exit(1)

if len(data['block_bits']) == 0:
    print("Error: No data in CSV")
    sys.exit(1)

# Plot
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

# Time vs Block Size (log scale)
ax1.semilogy(data['block_bits'], data['time'], 'bo-', linewidth=2, markersize=8)
ax1.set_xlabel('Block Size (bits)', fontsize=12)
ax1.set_ylabel('Time (sec)', fontsize=12)
ax1.set_title('Single Core Benchmark: Time vs Block Size', fontsize=13, fontweight='bold')
ax1.grid(True, which='both', alpha=0.3)

# Ops/sec vs Block Size
ops_per_sec = [o/t if t > 0 else 0 for o, t in zip(data['ops'], data['time'])]
ax2.plot(data['block_bits'], ops_per_sec, 'go-', linewidth=2, markersize=8)
ax2.set_xlabel('Block Size (bits)', fontsize=12)
ax2.set_ylabel('Ops/sec', fontsize=12)
ax2.set_title('Operations per Second', fontsize=13, fontweight='bold')
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('benchmark_results.png', dpi=150, bbox_inches='tight')
print(f"Plot saved to benchmark_results.png")
plt.show()
