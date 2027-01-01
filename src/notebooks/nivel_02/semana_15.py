# %% [markdown]
"""
# Semana 15 · Probabilidad y distribuciones en finanzas

Temas: distribución binomial (riesgo de crédito), Poisson (riesgo operativo), normal y
puntuación Z, primer cálculo de VaR, probabilidad condicional (Bayes) y valor esperado.
"""

# %%
from scipy import stats

# %% [markdown]
"""
## 1. Binomial: ¿cuántos créditos incumplen?

Un banco otorga $n$ créditos independientes, cada uno con probabilidad de incumplimiento $p$:

$$P(X = k) = \binom{n}{k} p^k (1-p)^{n-k}$$
"""

# %%
n, p = 20, 0.05
k = np.arange(0, 8)
tabla = pd.DataFrame({'P(X = k)': stats.binom.pmf(k, n, p), 'P(X ≤ k)': stats.binom.cdf(k, n, p)}, index=k)
display(tabla.round(4))

fig, ax = plt.subplots()
ax.bar(k, tabla['P(X = k)'])
ax.set_title(f'Incumplimientos en {n} créditos con p = {p:.0%}')
limpiar(ax, 'Número de incumplimientos', 'Probabilidad', leyenda=False)
plt.show()
print(f'Esperado: {n * p:.1f} incumplimientos; P(3 o más) = {1 - stats.binom.cdf(2, n, p):.4f}')

# %% [markdown]
"""
## 2. Poisson: eventos raros de riesgo operativo

Si en promedio ocurren $\lambda$ eventos por año (fraudes, caídas de sistema):

$$P(X = k) = \frac{e^{-\lambda}\lambda^k}{k!}$$

Comprobamos la fórmula contra una simulación.
"""

# %%
lam = 3
rng = np.random.default_rng(15)
simulados = rng.poisson(lam, 100_000)
k = np.arange(0, 11)
comparacion = pd.DataFrame({
    'Fórmula': stats.poisson.pmf(k, lam),
    'Simulación': [(simulados == x).mean() for x in k],
}, index=k)
comparacion.round(4)

# %% [markdown]
"""
## 3. Normal y puntuación Z

$$Z = \frac{x - \mu}{\sigma}$$

`stats.norm.cdf(z)` da la probabilidad acumulada (equivale a `DISTR.NORM.ESTAND.N` de Excel) y
`stats.norm.ppf(q)` su inversa (el cuantil).
"""

# %%
mu, sigma = 0.0005, 0.02
for x in [-0.0195, -0.0395, -0.0595]:
    z = (x - mu) / sigma
    print(f'Retorno {x:+.2%}: Z = {z:+.2f}, P(R < x) = {stats.norm.cdf(z):.4%}')

xs = np.linspace(-0.08, 0.08, 400)
fig, ax = plt.subplots()
ax.plot(xs * 100, stats.norm.pdf(xs, mu, sigma))
cola = xs < mu - 2 * sigma
ax.fill_between(xs[cola] * 100, stats.norm.pdf(xs[cola], mu, sigma), color='#d62728', alpha=0.4,
                label='Más de 2σ por debajo')
ax.set_title('Retornos diarios ~ Normal(0.05 %, 2 %)')
limpiar(ax, 'Retorno diario (%)', 'Densidad')
plt.show()

# %% [markdown]
"""
## 4. El primer VaR

El **Valor en Riesgo** al 99 % es la pérdida que sólo se supera el 1 % de los días:

$$VaR_{99\%} = -(\mu + z_{0.01}\,\sigma) \times \text{Valor del portafolio}$$
"""

# %%
valor = 1_000_000
for nivel in [0.95, 0.99]:
    z = stats.norm.ppf(1 - nivel)
    var = -(mu + z * sigma) * valor
    print(f'VaR {nivel:.0%} a 1 día: {dinero(var, 0)}  (z = {z:.3f})')

# Con 10 días (regla de la raíz del tiempo, ignorando la media)
print(f'VaR 99 % a 10 días ≈ {dinero(-stats.norm.ppf(0.01) * sigma * np.sqrt(10) * valor, 0)}')

# %% [markdown]
"""
## 5. Probabilidad condicional: el teorema de Bayes

Un modelo de alerta de fraude detecta 95 % de los fraudes y da falsa alarma en 2 % de las
operaciones legítimas. Si sólo 0.5 % de las operaciones son fraude, ¿qué probabilidad hay de
fraude cuando suena la alarma?

$$P(F \mid A) = \frac{P(A \mid F)\,P(F)}{P(A \mid F)P(F) + P(A \mid \bar F)P(\bar F)}$$
"""

# %%
def bayes(sensibilidad, falsos_positivos, prior):
    alarma = sensibilidad * prior + falsos_positivos * (1 - prior)
    return sensibilidad * prior / alarma

print(f'P(fraude | alarma) = {bayes(0.95, 0.02, 0.005):.2%}')
priors = np.linspace(0.001, 0.2, 100)
fig, ax = plt.subplots()
ax.plot(priors * 100, [bayes(0.95, 0.02, q) * 100 for q in priors])
ax.set_title('La probabilidad posterior depende mucho de la tasa base')
limpiar(ax, 'Fraudes en la población (%)', 'P(fraude | alarma) (%)', leyenda=False)
plt.show()

# %% [markdown]
"""
## 6. Valor esperado de un proyecto
"""

# %%
escenarios = pd.DataFrame({'probabilidad': [0.25, 0.50, 0.25], 'VPN': [-400, 150, 900]},
                          index=['Pesimista', 'Base', 'Optimista'])
ve = (escenarios['probabilidad'] * escenarios['VPN']).sum()
desv = np.sqrt((escenarios['probabilidad'] * (escenarios['VPN'] - ve) ** 2).sum())
print(f'VPN esperado = {ve:.1f}, desviación = {desv:.1f}, P(VPN < 0) = {escenarios.loc["Pesimista", "probabilidad"]:.0%}')

# %% [markdown]
"""
## Ejercicios

**Ejercicio 1.** Un fondo invierte en 5 startups con 20 % de probabilidad de éxito cada una.
¿Probabilidad de **exactamente 2** éxitos?
"""

# %%
p_dos = None  # ← tu cálculo aquí

# %%
comprobar('s15.1', p_dos)

# %% [solucion]
p_dos = stats.binom.pmf(2, 5, 0.20)

# %% [markdown]
"""
**Ejercicio 2.** Retorno diario con $\mu = 0.05\%$ y $\sigma = 2\%$. Responde con
`[Z de un retorno de −3.95 %, probabilidad de perder más de 3.95 %]`.
"""

# %%
z_y_prob = None  # ← tu cálculo aquí

# %%
comprobar('s15.2', z_y_prob)

# %% [solucion]
z = (-0.0395 - 0.0005) / 0.02
z_y_prob = [z, stats.norm.cdf(z)]

# %% [markdown]
"""
**Ejercicio 3.** Un banco tiene en promedio 3 fallas operativas graves al año. ¿Cuál es la
probabilidad de que tenga **5 o más** en un año?
"""

# %%
p_cinco_o_mas = None  # ← tu cálculo aquí

# %%
comprobar('s15.3', p_cinco_o_mas)

# %% [solucion]
p_cinco_o_mas = 1 - stats.poisson.cdf(4, 3)

# %% [markdown]
"""
**Ejercicio 4.** Calcula el VaR paramétrico al 99 % a un día de un portafolio de $2,500,000
con $\mu = 0.04\%$ y $\sigma = 1.5\%$ diarios.
"""

# %%
var_99 = None  # ← tu cálculo aquí

# %%
comprobar('s15.4', var_99)

# %% [solucion]
var_99 = -(0.0004 + stats.norm.ppf(0.01) * 0.015) * 2_500_000
