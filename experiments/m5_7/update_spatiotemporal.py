with open('experiments/m5_7/benchmarks.py', 'r') as f:
    text = f.read()

old_ret = """        if noise_level > 0.0:
            rng = np.random.default_rng(random_seed)
            values += rng.normal(0.0, noise_level * np.std(values), values.shape)

        return SpatiotemporalField(grid=grid, time_grid=time_grid, values=values)"""

new_ret = """        u_clean = values.copy()
        if noise_level > 0.0:
            rng = np.random.default_rng(random_seed)
            values = values + rng.normal(0.0, noise_level * np.std(values), values.shape)

        u_t_true = np.zeros_like(values)
        for i in range(Nt):
            u_t_true[i] = self.rhs_spatial(u_clean[i], grid.x)

        return SpatiotemporalField(
            id=f"{self.name}_{random_seed}",
            pde_name=self.name,
            x=grid.x,
            t=time_grid.t,
            u=values,
            channel_names=["u"],
            boundary_condition=self.boundary_condition,
            spatial_dim=1,
            noise_level=noise_level,
            u_clean=u_clean,
            u_t_true=u_t_true,
            true_parameters=self.parameters.copy(),
        )"""

text = text.replace(old_ret, new_ret)

with open('experiments/m5_7/benchmarks.py', 'w') as f:
    f.write(text)

print('Updated SpatiotemporalField return in benchmarks.py.')
