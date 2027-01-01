# %% [markdown]
"""
# Semana 14 · Estadística descriptiva: tendencia central y dispersión

Temas: media, mediana y moda; varianza y desviación estándar (muestral vs. poblacional);
coeficiente de variación; asimetría y curtosis; media aritmética frente a geométrica;
covarianza y correlación.
"""

# %% [markdown]
"""
## 1. Dos fondos con rendimientos simulados

Simulamos 10 años de rendimientos mensuales de dos fondos: uno conservador y uno agresivo con
"colas gordas" (distribución t de Student).
"""

# %%
from scipy import stats

rng = np.random.default_rng(14)
meses = pd.period_range('2015-01', periods=120, freq='M')
fondos = pd.DataFrame({
    'Conservador': rng.normal(0.005, 0.015, 120),
    'Agresivo': 0.010 + 0.04 * rng.standard_t(4, 120) / np.sqrt(2),
}, index=meses)
fondos.head()

# %% [markdown]
"""
## 2. Tendencia central y dispersión

`describe()` resume casi todo. Ojo: pandas usa la varianza **muestral** (divisor $n-1$) por
omisión; numpy, la **poblacional** ($n$).
"""

# %%
resumen = fondos.describe().T
resumen['mediana'] = fondos.median()
resumen['CV'] = resumen['std'] / resumen['mean']
resumen['asimetría'] = fondos.apply(stats.skew)
resumen['curtosis exceso'] = fondos.apply(stats.kurtosis)
display(resumen.round(4))

x = fondos['Conservador'].to_numpy()
print(f'Varianza muestral (pandas, ddof=1):   {fondos["Conservador"].var():.6f}')
print(f'Varianza poblacional (numpy, ddof=0): {x.var():.6f}')
print(f'Varianza muestral con numpy:          {x.var(ddof=1):.6f}')

# %% [markdown]
"""
El **coeficiente de variación** (CV = σ / μ) mide el riesgo por unidad de rendimiento: sirve
para comparar activos con medias distintas. Una **curtosis en exceso** positiva indica colas más
gordas que la normal: eventos extremos más frecuentes de lo que la campana predice.

## 3. Histogramas: ¿se parecen a una normal?
"""

# %%
fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
for ax, nombre in zip(axes, fondos):
    serie = fondos[nombre]
    ax.hist(serie, bins=25, density=True, alpha=0.6, label='Datos')
    xs = np.linspace(serie.min(), serie.max(), 200)
    ax.plot(xs, stats.norm.pdf(xs, serie.mean(), serie.std()), color='#d62728', label='Normal ajustada')
    ax.set_title(nombre)
    limpiar(ax, 'Rendimiento mensual', 'Densidad')
plt.show()

# %% [markdown]
"""
## 4. Media aritmética frente a geométrica

La aritmética es el mejor estimador del rendimiento de **un periodo**; la geométrica dice cuánto
creció **realmente** el dinero. La diferencia aproximada es $\sigma^2/2$: más volatilidad, más
"arrastre".
"""

# %%
for nombre in fondos:
    r = fondos[nombre]
    aritmetica = r.mean()
    geometrica = (1 + r).prod() ** (1 / len(r)) - 1
    print(f'{nombre:12s} aritmética {aritmetica:.4%}  geométrica {geometrica:.4%}  '
          f'diferencia {aritmetica - geometrica:.4%}  σ²/2 = {r.var() / 2:.4%}')

riqueza = 100 * (1 + fondos).cumprod()
fig, ax = plt.subplots()
riqueza.plot(ax=ax)
ax.set_title('Evolución de $100')
limpiar(ax, None, '$')
plt.show()

# %% [markdown]
"""
## 5. Covarianza y correlación

La correlación (entre −1 y 1) mide cómo se mueven **juntos** dos activos. Es la base de la
diversificación que veremos en la semana 39.
"""

# %%
mercado = rng.normal(0.008, 0.04, 120)
activos = pd.DataFrame({
    'Mercado': mercado,
    'Acción cíclica': 1.3 * mercado + rng.normal(0, 0.02, 120),
    'Acción defensiva': 0.5 * mercado + rng.normal(0.003, 0.015, 120),
    'Oro': -0.2 * mercado + rng.normal(0.004, 0.03, 120),
})
display(activos.cov().round(5))
activos.corr().style.background_gradient(cmap='RdBu_r', vmin=-1, vmax=1).format('{:.2f}')

# %% [markdown]
"""
## Ejercicios

Rendimientos anuales (%) de un portafolio inmobiliario (sesión 4):
`[8, 12, -4, 15, 9, 11, -2, 13]`. Responde **en las mismas unidades (%)**.
"""

# %%
datos = np.array([8, 12, -4, 15, 9, 11, -2, 13])

# %% [markdown]
"""
**Ejercicio 1.** Calcula `[media, mediana]`.
"""

# %%
centro = None  # ← tu cálculo aquí

# %%
comprobar('s14.1', centro)

# %% [solucion]
centro = [datos.mean(), np.median(datos)]

# %% [markdown]
"""
**Ejercicio 2.** Calcula la varianza **muestral**.
"""

# %%
varianza = None  # ← tu cálculo aquí

# %%
comprobar('s14.2', varianza)

# %% [solucion]
varianza = datos.var(ddof=1)

# %% [markdown]
"""
**Ejercicio 3.** Calcula el coeficiente de variación (desviación estándar muestral / media).
"""

# %%
cv = None  # ← tu cálculo aquí

# %%
comprobar('s14.3', cv)

# %% [solucion]
cv = datos.std(ddof=1) / datos.mean()

# %% [markdown]
"""
**Ejercicio 4.** Calcula el rendimiento **geométrico** anual (en %).
"""

# %%
geometrico = None  # ← tu cálculo aquí

# %%
comprobar('s14.4', geometrico)

# %% [solucion]
geometrico = (np.prod(1 + datos / 100) ** (1 / len(datos)) - 1) * 100
