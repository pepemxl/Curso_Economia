# %% [markdown]
"""
# Semana 32 · Gestión del riesgo: VaR, CVaR y cobertura

Temas: volatilidad, VaR paramétrico, histórico y Monte Carlo; Expected Shortfall (CVaR);
*backtesting* del VaR (prueba de Kupiec) y cobertura con futuros usando la beta.
"""

# %%
from scipy import stats

# %% [markdown]
"""
## 1. Un portafolio con colas gordas

Simulamos 4 años de rendimientos diarios con una t de Student (colas más gordas que la normal),
como los mercados reales.
"""

# %%
rng = np.random.default_rng(32)
dias = 1_000
valor = 5_000_000
rend = 0.0003 + 0.012 * rng.standard_t(4, dias) / np.sqrt(2)     # σ ≈ 1.2 %
rend = pd.Series(rend, index=pd.bdate_range('2021-01-04', periods=dias), name='rendimiento')

sigma = rend.std()
print(f'Volatilidad diaria {sigma:.3%} | anualizada {sigma * np.sqrt(252):.2%}')
print(f'Curtosis en exceso: {stats.kurtosis(rend):.2f} (0 en una normal)')

# %% [markdown]
"""
## 2. Tres maneras de calcular el VaR al 99 %
"""

# %%
alfa = 0.99

# Paramétrico (normal)
var_param = -(rend.mean() + stats.norm.ppf(1 - alfa) * sigma) * valor
# Histórico: el percentil 1 de los rendimientos observados
var_hist = -np.quantile(rend, 1 - alfa) * valor
# Monte Carlo: simulamos con la distribución ajustada (t de Student)
df, loc, escala = stats.t.fit(rend)
simulados = stats.t.rvs(df, loc, escala, size=200_000, random_state=rng)
var_mc = -np.quantile(simulados, 1 - alfa) * valor

vars_ = pd.Series({'Paramétrico (normal)': var_param, 'Histórico': var_hist, 'Monte Carlo (t)': var_mc})
vars_.map(lambda x: dinero(x, 0))

# %% [markdown]
"""
El VaR normal **subestima** el riesgo cuando las colas son gordas.

## 3. Expected Shortfall (CVaR)

El VaR dice "no perderás más de X el 99 % de los días", pero no dice **cuánto** pierdes el 1 %
restante. El CVaR es el promedio de esas pérdidas extremas. Basilea lo usa desde FRTB.

Para una normal: $ES_\alpha = \sigma \,\varphi(z_\alpha)/(1 - \alpha)$.
"""

# %%
umbral = np.quantile(rend, 1 - alfa)
es_hist = -rend[rend <= umbral].mean() * valor
es_param = sigma * stats.norm.pdf(stats.norm.ppf(alfa)) / (1 - alfa) * valor
print(f'ES histórico: {dinero(es_hist, 0)}   ES normal: {dinero(es_param, 0)}')

fig, ax = plt.subplots()
ax.hist(rend * 100, bins=80, color='#1f77b4', alpha=0.7)
ax.axvline(umbral * 100, color='#d62728', linestyle='--', label='VaR 99 % (histórico)')
ax.axvline(rend[rend <= umbral].mean() * 100, color='#9467bd', linestyle='--', label='ES 99 % (histórico)')
ax.set_title('Rendimientos diarios, VaR y Expected Shortfall')
limpiar(ax, 'Rendimiento diario (%)', 'Frecuencia')
plt.show()

# %% [markdown]
"""
## 4. Backtesting: ¿el modelo acierta?

Con un VaR al 99 % esperamos **1 excepción cada 100 días**. La prueba de Kupiec compara las
excepciones observadas con las esperadas; si el p-value es bajo, el modelo falla.
"""

# %%
def kupiec(excepciones, n, p):
    tasa = excepciones / n
    if excepciones in (0, n):
        lr = -2 * n * np.log(1 - p) if excepciones == 0 else -2 * n * np.log(p)
    else:
        lr = -2 * ((n - excepciones) * np.log((1 - p) / (1 - tasa)) + excepciones * np.log(p / tasa))
    return lr, stats.chi2.sf(lr, 1)

# VaR "en vivo": ventana móvil de 250 días, se compara con el rendimiento del día siguiente
ventana = 250
sigma_movil = rend.rolling(ventana).std().shift(1)
var_normal = -stats.norm.ppf(0.01) * sigma_movil
var_historico = -rend.rolling(ventana).quantile(0.01).shift(1)
prueba = pd.DataFrame({'rend': rend, 'normal': var_normal, 'histórico': var_historico}).dropna()

for modelo in ['normal', 'histórico']:
    exc = int((prueba['rend'] < -prueba[modelo]).sum())
    lr, p = kupiec(exc, len(prueba), 0.01)
    print(f'{modelo:10s}: {exc} excepciones en {len(prueba)} días (esperadas {0.01 * len(prueba):.1f}), '
          f'p-value Kupiec = {p:.3f}')

# %% [markdown]
"""
## 5. Cobertura con futuros

Para neutralizar el riesgo de mercado de un portafolio con beta $\beta$:

$$N = \frac{V_{portafolio} \times \beta}{V_{contrato}}$$
"""

# %%
def contratos_cobertura(valor_portafolio, beta, valor_contrato, beta_objetivo=0.0):
    return (beta - beta_objetivo) * valor_portafolio / valor_contrato

for objetivo in [0.0, 0.5]:
    n = contratos_cobertura(5_000_000, 1.2, 250_000, objetivo)
    print(f'Para llevar la beta de 1.2 a {objetivo}: vender {n:.1f} contratos')

# Efecto de la cobertura ante una caída del índice de 10 %
caida = -0.10
sin_cobertura = 5_000_000 * 1.2 * caida
ganancia_futuros = -24 * 250_000 * caida
print(f'Caída del índice 10 %: portafolio {dinero(sin_cobertura, 0)}, futuros {dinero(ganancia_futuros, 0)}, '
      f'neto {dinero(sin_cobertura + ganancia_futuros, 0)}')

# %% [markdown]
"""
## Ejercicios

Portafolio de $5,000,000 (sesión 4), $\sigma$ diaria de 2 %, $\mu = 0$, 99 % de confianza
($z = 2.326$).

**Ejercicio 1.** VaR paramétrico a 1 día (usa $z = 2.326$).
"""

# %%
var_1d = None  # ← tu cálculo aquí

# %%
comprobar('s32.1', var_1d)

# %% [solucion]
var_1d = 5_000_000 * 0.02 * 2.326

# %% [markdown]
"""
**Ejercicio 2.** VaR a 10 días con la regla de la raíz del tiempo.
"""

# %%
var_10d = None  # ← tu cálculo aquí

# %%
comprobar('s32.2', var_10d)

# %% [solucion]
var_10d = var_1d * np.sqrt(10)

# %% [markdown]
"""
**Ejercicio 3.** Con beta 1.2 y futuros de $250,000 por contrato, ¿cuántos contratos hay que
vender para una cobertura completa?
"""

# %%
n_contratos = None  # ← tu cálculo aquí

# %%
comprobar('s32.3', n_contratos)

# %% [solucion]
n_contratos = contratos_cobertura(5_000_000, 1.2, 250_000)

# %% [markdown]
"""
**Ejercicio 4.** Calcula el Expected Shortfall paramétrico (normal) al 99 % a 1 día de ese
portafolio. Usa `stats.norm.ppf(0.99)` para el cuantil exacto.
"""

# %%
es_1d = None  # ← tu cálculo aquí

# %%
comprobar('s32.4', es_1d)

# %% [solucion]
es_1d = 0.02 * stats.norm.pdf(stats.norm.ppf(0.99)) / 0.01 * 5_000_000
