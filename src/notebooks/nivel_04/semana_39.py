# %% [markdown]
"""
# Semana 39 · Teoría de portafolios, asset allocation y gestión de fondos

Temas: diversificación con dos activos, riesgo sistemático y no sistemático, frontera
eficiente, portafolio de mínima varianza y tangente (máximo Sharpe), línea del mercado de
capitales y asignación según el perfil del cliente.
"""

# %%
from scipy.optimize import minimize

# %% [markdown]
"""
## 1. Dos activos: la correlación lo es todo

$$\sigma_p^2 = w_1^2\sigma_1^2 + w_2^2\sigma_2^2 + 2w_1w_2\rho\,\sigma_1\sigma_2$$

Mientras $\rho < 1$, el riesgo del portafolio es **menor** que el promedio ponderado de los
riesgos.
"""

# %%
r1, s1, r2, s2 = 0.12, 0.15, 0.08, 0.05
w = np.linspace(0, 1, 101)

fig, ax = plt.subplots()
for rho in [1.0, 0.5, 0.0, -0.5, -1.0]:
    vol = np.sqrt(w ** 2 * s1 ** 2 + (1 - w) ** 2 * s2 ** 2 + 2 * w * (1 - w) * rho * s1 * s2)
    ax.plot(vol * 100, (w * r1 + (1 - w) * r2) * 100, label=f'ρ = {rho}')
ax.set_title('Combinaciones de dos fondos según su correlación')
limpiar(ax, 'Volatilidad (%)', 'Rendimiento esperado (%)')
plt.show()

def peso_minima_varianza(s1, s2, rho):
    cov = rho * s1 * s2
    return (s2 ** 2 - cov) / (s1 ** 2 + s2 ** 2 - 2 * cov)

print(f'Peso en el fondo 1 del portafolio de mínima varianza (ρ = 0.2): {peso_minima_varianza(s1, s2, 0.2):.2%}')

# %% [markdown]
"""
## 2. ¿Cuántos activos hacen falta?

Con $N$ activos iguales (volatilidad $\sigma$, correlación $\rho$) pesados por igual:

$$\sigma_p^2 = \sigma^2\left[\frac{1}{N} + \left(1 - \frac{1}{N}\right)\rho\right]$$

Al crecer $N$, el riesgo cae hacia el **piso sistemático** $\sigma\sqrt\rho$, que no se puede
diversificar.
"""

# %%
n = np.arange(1, 61)
sigma, rho = 0.30, 0.25
vol_n = sigma * np.sqrt(1 / n + (1 - 1 / n) * rho)
fig, ax = plt.subplots()
ax.plot(n, vol_n * 100, label='Volatilidad del portafolio')
ax.axhline(sigma * np.sqrt(rho) * 100, color='#d62728', linestyle='--', label='Riesgo sistemático')
ax.set_title('Diversificación: el riesgo específico desaparece')
limpiar(ax, 'Número de acciones', 'Volatilidad (%)')
plt.show()
print(f'Con 20 acciones se elimina {(sigma - vol_n[19]) / (sigma - sigma * np.sqrt(rho)):.0%} del riesgo diversificable')

# %% [markdown]
"""
## 3. La frontera eficiente con cuatro clases de activo
"""

# %%
clases = ['Acciones MX', 'Acciones globales', 'Bonos gubernamentales', 'Bienes raíces (FIBRAs)']
mu = np.array([0.11, 0.10, 0.075, 0.09])
vol = np.array([0.20, 0.17, 0.05, 0.14])
corr = np.array([[1.00, 0.65, 0.10, 0.50],
                 [0.65, 1.00, 0.05, 0.40],
                 [0.10, 0.05, 1.00, 0.20],
                 [0.50, 0.40, 0.20, 1.00]])
cov = np.outer(vol, vol) * corr
rf = 0.06

def estadisticas(w):
    r = w @ mu
    s = np.sqrt(w @ cov @ w)
    return r, s, (r - rf) / s

# Portafolios aleatorios (sin ventas en corto)
rng = np.random.default_rng(39)
pesos = rng.dirichlet(np.ones(4), 15_000)
rets = pesos @ mu
vols = np.sqrt(np.einsum('ij,jk,ik->i', pesos, cov, pesos))

# Frontera: mínima varianza para cada rendimiento objetivo
restr_suma = {'type': 'eq', 'fun': lambda w: w.sum() - 1}
limites = [(0, 1)] * 4
frontera = []
for objetivo in np.linspace(mu.min(), mu.max(), 40):
    res = minimize(lambda w: w @ cov @ w, np.full(4, 0.25), bounds=limites,
                   constraints=[restr_suma, {'type': 'eq', 'fun': lambda w, o=objetivo: w @ mu - o}])
    frontera.append((np.sqrt(res.fun), objetivo))
frontera = np.array(frontera)

# Portafolio tangente: máximo Sharpe
tangente = minimize(lambda w: -estadisticas(w)[2], np.full(4, 0.25), bounds=limites, constraints=[restr_suma]).x
r_t, s_t, sh_t = estadisticas(tangente)

fig, ax = plt.subplots()
sc = ax.scatter(vols * 100, rets * 100, c=(rets - rf) / vols, cmap='viridis', s=4, alpha=0.5)
plt.colorbar(sc, ax=ax, label='Sharpe')
ax.plot(frontera[:, 0] * 100, frontera[:, 1] * 100, color='black', linewidth=2, label='Frontera eficiente')
xs = np.linspace(0, 0.20, 10)
ax.plot(xs * 100, (rf + sh_t * xs) * 100, '--', color='#d62728', label='Línea del mercado de capitales')
ax.scatter([s_t * 100], [r_t * 100], color='#d62728', s=80, zorder=3, label='Portafolio tangente')
ax.set_title('Frontera eficiente y portafolio de máximo Sharpe')
limpiar(ax, 'Volatilidad (%)', 'Rendimiento esperado (%)')
plt.show()
pd.Series(tangente, index=clases).map(pct)

# %% [markdown]
"""
## 4. Asset allocation según el perfil

Todos los inversionistas deberían tener el **mismo** portafolio riesgoso (el tangente) y ajustar
el riesgo mezclándolo con el activo libre de riesgo. Con aversión al riesgo $A$, la fracción
óptima en el portafolio riesgoso es $y^* = (E[R_t] - r_f) / (A\,\sigma_t^2)$.
"""

# %%
perfiles = pd.DataFrame({'aversión A': [8, 4, 2]}, index=['Conservador', 'Moderado', 'Agresivo'])
perfiles['% en portafolio riesgoso'] = (r_t - rf) / (perfiles['aversión A'] * s_t ** 2)
perfiles['rendimiento esperado'] = rf + perfiles['% en portafolio riesgoso'] * (r_t - rf)
perfiles['volatilidad'] = perfiles['% en portafolio riesgoso'] * s_t
perfiles.style.format({'% en portafolio riesgoso': '{:.0%}', 'rendimiento esperado': '{:.2%}', 'volatilidad': '{:.2%}'})

# %% [markdown]
"""
## Ejercicios

Fondos de la sesión 4: Alfa rinde 12 % con volatilidad 15 %; Beta rinde 8 % con volatilidad
5 %; tasa libre de riesgo 3 %.

**Ejercicio 1.** Ratios de Sharpe: `[Sharpe Alfa, Sharpe Beta]`.
"""

# %%
sharpes = None  # ← tu cálculo aquí

# %%
comprobar('s39.1', sharpes)

# %% [solucion]
sharpes = [(0.12 - 0.03) / 0.15, (0.08 - 0.03) / 0.05]

# %% [markdown]
"""
**Ejercicio 2.** Volatilidad de un portafolio 50 % Alfa y 50 % Beta si su correlación es 0.2.
"""

# %%
vol_mezcla = None  # ← tu cálculo aquí

# %%
comprobar('s39.2', vol_mezcla)

# %% [solucion]
vol_mezcla = np.sqrt(0.25 * 0.15 ** 2 + 0.25 * 0.05 ** 2 + 2 * 0.25 * 0.2 * 0.15 * 0.05)

# %% [markdown]
"""
**Ejercicio 3.** Peso en Alfa del portafolio de **mínima varianza** de los dos fondos (ρ = 0.2).
"""

# %%
w_min_var = None  # ← tu cálculo aquí

# %%
comprobar('s39.3', w_min_var)

# %% [solucion]
w_min_var = peso_minima_varianza(0.15, 0.05, 0.2)

# %% [markdown]
"""
**Ejercicio 4.** Volatilidad de un portafolio de 20 acciones pesadas por igual, cada una con
volatilidad de 30 % y correlación de 0.25 entre sí.
"""

# %%
vol_20 = None  # ← tu cálculo aquí

# %%
comprobar('s39.4', vol_20)

# %% [solucion]
vol_20 = 0.30 * np.sqrt(1 / 20 + (1 - 1 / 20) * 0.25)
