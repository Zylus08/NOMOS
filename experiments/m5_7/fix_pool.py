with open('experiments/m5_7/benchmarks.py', 'r') as f:
    text = f.read()

text = text.replace('pool.append(u0)', 'pool.append((f"{family_name}_{i}", u0, 1.0))')
text = text.replace('pool.append(np.sin(x + i))', 'pool.append((f"default_{i}", np.sin(x + i), 1.0))')
text = text.replace('-> List[np.ndarray]:', '-> List[Tuple[str, np.ndarray, float]]:')

with open('experiments/m5_7/benchmarks.py', 'w') as f:
    f.write(text)

print('Updated build_benchmark_pool in benchmarks.py successfully.')
