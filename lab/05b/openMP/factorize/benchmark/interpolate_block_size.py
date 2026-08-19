#!/usr/bin/env python3

import csv
import numpy as np

# Read benchmark data
data = []
with open('benchmark_results.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        bits = int(row['block_dim_bits'])
        avg_time = float(row['avg_time_per_block'])
        data.append((bits, avg_time))

data.sort()

for bits, avg_time in data:
    print(f"{bits:14d} | {avg_time:.6e}")
print()

# Polynomial interpolation
x = np.array([d[0] for d in data])
y = np.array([d[1] for d in data])

# Linear fit
coeffs = np.polyfit(x, y, 1)
poly = np.poly1d(coeffs)


# Estimate maximum block size for 24 hours
TIME_LIMIT = 86400  # seconds
modified_coeffs = list(coeffs)
modified_coeffs[-1] -= TIME_LIMIT

roots = np.roots(modified_coeffs)
real_positive_roots = [r.real for r in roots if np.isreal(r) and r.real > 0]

max_bits = min(real_positive_roots)
max_size = 2 ** max_bits
max_time = poly(max_bits)

MODULUS_BITS = 128
PRIME_BITS = MODULUS_BITS // 2
max_block_addr_bits = PRIME_BITS - int(max_bits)
max_blocks = 2 ** max_block_addr_bits


for bits, measured_time in data:
    predicted_time = poly(bits)
    error = abs(predicted_time - measured_time) / measured_time * 100
    print(f"{bits:14d} | {measured_time:17.6e} | {predicted_time:18.6e} | {error:8.2f}%")
