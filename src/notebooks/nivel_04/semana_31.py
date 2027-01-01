# %% [markdown]
"""
# Semana 31 · Identificación y medición de riesgos: mercado, crédito y operativo

Temas: pérdida esperada (PD × LGD × EAD), pérdida inesperada y capital económico con el modelo
de Vasicek, simulación de una cartera de créditos y el modelo de frecuencia–severidad del riesgo
operativo.
"""

# %%
from scipy import stats

# %% [markdown]
"""
## 1. Pérdida esperada de una cartera

$$EL = PD \times LGD \times EAD$$

La pérdida esperada es un **costo del negocio**: se cubre con provisiones y se cobra en la
tasa del préstamo.
"""

# %%
cartera = pd.DataFrame({
    'EAD': [50e6, 20e6, 35e6, 10e6, 80e6],
    'PD': [0.08, 0.015, 0.03, 0.12, 0.005],
    'LGD': [0.70, 0.45, 0.40, 0.60, 0.35],
}, index=['Petrolera', 'Retail', 'Inmobiliaria', 'Startup', 'Gobierno estatal'])
cartera['EL'] = cartera['PD'] * cartera['LGD'] * cartera['EAD']
cartera['EL / EAD'] = cartera['EL'] / cartera['EAD']
print(f'Pérdida esperada total: {dinero(cartera["EL"].sum(), 0)} '
      f'({cartera["EL"].sum() / cartera["EAD"].sum():.2%} de la exposición)')
cartera.style.format({'EAD': '{:,.0f}', 'PD': '{:.1%}', 'LGD': '{:.0%}', 'EL': '{:,.0f}', 'EL / EAD': '{:.2%}'})

# %% [markdown]
"""
## 2. Pérdida inesperada: simulamos la cartera

Los incumplimientos **no son independientes**: en una recesión fallan muchos a la vez. El
modelo de un factor (Vasicek) lo captura con una correlación $\rho$ con la economía. Simulamos
50,000 años posibles.
"""

# %%
rng = np.random.default_rng(31)
N, rho = 50_000, 0.15
umbrales = stats.norm.ppf(cartera['PD'].to_numpy())

economia = rng.standard_normal((N, 1))
idiosincratico = rng.standard_normal((N, len(cartera)))
activos = np.sqrt(rho) * economia + np.sqrt(1 - rho) * idiosincratico
default = activos < umbrales
perdidas = (default * (cartera['LGD'] * cartera['EAD']).to_numpy()).sum(axis=1)

el_sim = perdidas.mean()
var_999 = np.quantile(perdidas, 0.999)
print(f'Pérdida esperada (simulada): {dinero(el_sim, 0)}')
print(f'Pérdida al 99.9 %:           {dinero(var_999, 0)}')
print(f'Capital económico (UL):      {dinero(var_999 - el_sim, 0)}')

fig, ax = plt.subplots()
ax.hist(perdidas / 1e6, bins=60, color='#9467bd', alpha=0.75)
ax.axvline(el_sim / 1e6, color='black', linestyle='--', label='Pérdida esperada')
ax.axvline(var_999 / 1e6, color='#d62728', linestyle='--', label='Percentil 99.9 %')
ax.set_yscale('log')
ax.set_title('Distribución de pérdidas de la cartera')
limpiar(ax, 'Pérdida (millones)', 'Frecuencia (escala log)')
plt.show()

# %% [markdown]
"""
## 3. La fórmula de Basilea (IRB)

Basilea calcula la tasa de incumplimiento en el "peor año en mil" con la fórmula de Vasicek:

$$WCDR = N\left(\frac{N^{-1}(PD) + \sqrt\rho\,N^{-1}(0.999)}{\sqrt{1-\rho}}\right)$$

$$\text{Capital} = (WCDR - PD) \times LGD \times EAD$$
"""

# %%
def wcdr(pd_, rho, confianza=0.999):
    return stats.norm.cdf((stats.norm.ppf(pd_) + np.sqrt(rho) * stats.norm.ppf(confianza)) / np.sqrt(1 - rho))

cartera['WCDR'] = wcdr(cartera['PD'], rho)
cartera['Capital IRB'] = (cartera['WCDR'] - cartera['PD']) * cartera['LGD'] * cartera['EAD']
print(f'Capital por la fórmula (suma de créditos): {dinero(cartera["Capital IRB"].sum(), 0)}')
cartera[['PD', 'WCDR', 'Capital IRB']].round(4)

# %% [markdown]
"""
La fórmula de Basilea da **menos** capital que la simulación. No es un error: la fórmula supone
una cartera **muy granular** (miles de créditos pequeños), donde sólo importa el riesgo
sistemático. Nuestra cartera tiene cinco créditos y uno solo puede costar 35 millones: es
riesgo de **concentración**, y por eso Basilea lo trata aparte (Pilar 2). Prueba a repartir la
misma exposición en 500 créditos y verás cómo la simulación se acerca a la fórmula.
"""

# %% [markdown]
"""
## 4. Riesgo operativo: frecuencia y severidad

El número de eventos al año sigue una Poisson; el monto de cada uno, una lognormal (muchos
eventos pequeños y algunos enormes).
"""

# %%
frecuencia = rng.poisson(12, N)                       # 12 eventos al año en promedio
perdida_anual = np.array([rng.lognormal(np.log(50_000), 1.6, k).sum() for k in frecuencia])
print(f'Pérdida operativa media: {dinero(perdida_anual.mean(), 0)}')
print(f'Percentil 99.9 %:        {dinero(np.quantile(perdida_anual, 0.999), 0)}')
print(f'El 1 % de años peores concentra {perdida_anual[perdida_anual > np.quantile(perdida_anual, 0.99)].sum() / perdida_anual.sum():.1%} de toda la pérdida')

# %% [markdown]
"""
## Ejercicios

Petrolera (sesión 4): EAD 50 millones, recuperación de 30 % (LGD 70 %); su PD sube de 2 % a 8 %.

**Ejercicio 1.** Calcula la pérdida esperada con PD = 8 %.
"""

# %%
el_petrolera = None  # ← tu cálculo aquí

# %%
comprobar('s31.1', el_petrolera)

# %% [solucion]
el_petrolera = 0.08 * 0.70 * 50_000_000

# %% [markdown]
"""
**Ejercicio 2.** ¿Cuánto **aumentó** la provisión requerida al pasar la PD de 2 % a 8 %?
"""

# %%
aumento_provision = None  # ← tu cálculo aquí

# %%
comprobar('s31.2', aumento_provision)

# %% [solucion]
aumento_provision = el_petrolera - 0.02 * 0.70 * 50_000_000

# %% [markdown]
"""
**Ejercicio 3.** Con la fórmula de Basilea ($\rho = 0.12$, 99.9 %), calcula el capital por
pérdida inesperada que exige la petrolera con PD = 8 %.
"""

# %%
capital_petrolera = None  # ← tu cálculo aquí

# %%
comprobar('s31.3', capital_petrolera)

# %% [solucion]
capital_petrolera = (wcdr(0.08, 0.12) - 0.08) * 0.70 * 50_000_000

# %% [markdown]
"""
**Ejercicio 4.** ¿Cuál es la pérdida esperada total de una cartera de 200 créditos idénticos de
$250,000 cada uno con PD de 3 % y LGD de 45 %?
"""

# %%
el_cartera = None  # ← tu cálculo aquí

# %%
comprobar('s31.4', el_cartera)

# %% [solucion]
el_cartera = 200 * 250_000 * 0.03 * 0.45
