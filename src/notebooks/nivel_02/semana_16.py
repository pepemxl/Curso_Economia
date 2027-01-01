# %% [markdown]
"""
# Semana 16 · Inferencia, pruebas de hipótesis y regresión lineal

Temas: intervalos de confianza, pruebas t y p-value, regresión lineal simple (la beta de una
acción), regresión múltiple por mínimos cuadrados e interpretación de la salida.
"""

# %%
from scipy import stats

# %% [markdown]
"""
## 1. ¿El rendimiento promedio de una estrategia es distinto de cero?

$H_0: \mu = 0$ frente a $H_1: \mu \neq 0$. El estadístico es

$$t = \frac{\bar x - \mu_0}{s / \sqrt n}$$

y el **p-value** es la probabilidad de ver un $t$ tan extremo **si $H_0$ fuera cierta**.
"""

# %%
rng = np.random.default_rng(16)
estrategia = rng.normal(0.006, 0.04, 60)        # 60 meses

n = len(estrategia)
media, s = estrategia.mean(), estrategia.std(ddof=1)
t_manual = media / (s / np.sqrt(n))
p_manual = 2 * stats.t.sf(abs(t_manual), df=n - 1)
prueba = stats.ttest_1samp(estrategia, 0)

print(f'Media mensual: {media:.4%}  desviación: {s:.4%}')
print(f't manual = {t_manual:.3f}, p = {p_manual:.4f}')
print(f'scipy    t = {prueba.statistic:.3f}, p = {prueba.pvalue:.4f}')
print('¿Rechazo H0 al 5 %?', p_manual < 0.05)

ic = stats.t.interval(0.95, df=n - 1, loc=media, scale=s / np.sqrt(n))
print(f'IC 95 % para la media: [{ic[0]:.4%}, {ic[1]:.4%}]')

# %% [markdown]
"""
Aunque la media sea positiva, con 60 meses de datos muy volátiles **no se puede descartar** que
la estrategia no tenga ventaja. Prueba con 240 meses: el error estándar cae con $\sqrt n$.

### ¿Qué tan seguido se equivoca una prueba?

Si $H_0$ es cierta, una prueba al 5 % la rechaza (por error) **5 % de las veces**. Lo
comprobamos con 2,000 estrategias sin ninguna ventaja: el famoso problema de probar muchas
estrategias y quedarse con la "ganadora".
"""

# %%
sin_ventaja = rng.normal(0, 0.04, (2_000, 60))
p_values = stats.ttest_1samp(sin_ventaja, 0, axis=1).pvalue
print(f'Estrategias "significativas" por pura suerte: {(p_values < 0.05).mean():.1%}')

# %% [markdown]
"""
## 2. Regresión simple: la beta de una acción

$$R_{acción} = \alpha + \beta R_{mercado} + \varepsilon$$

La pendiente $\beta$ mide la sensibilidad al mercado; la usaremos en el CAPM (semana 24).
"""

# %%
mercado = rng.normal(0.008, 0.045, 60)
accion = 0.002 + 1.35 * mercado + rng.normal(0, 0.03, 60)

reg = stats.linregress(mercado, accion)
print(f'β = {reg.slope:.3f}  α = {reg.intercept:.4f}  R² = {reg.rvalue ** 2:.3f}  p(β) = {reg.pvalue:.2e}')
print(f'β por la fórmula cov/var: {np.cov(accion, mercado)[0, 1] / mercado.var(ddof=1):.3f}')

fig, ax = plt.subplots()
ax.scatter(mercado * 100, accion * 100, alpha=0.7, label='Meses')
xs = np.linspace(mercado.min(), mercado.max(), 10)
ax.plot(xs * 100, (reg.intercept + reg.slope * xs) * 100, color='#d62728', label=f'β = {reg.slope:.2f}')
ax.set_title('Rendimiento de la acción frente al mercado')
limpiar(ax, 'Mercado (%)', 'Acción (%)')
plt.show()

# %% [markdown]
"""
## 3. Regresión múltiple por mínimos cuadrados

$$\hat\beta = (X^\top X)^{-1} X^\top y \qquad \text{Var}(\hat\beta) = \hat\sigma^2 (X^\top X)^{-1}$$

Construimos la tabla de salida completa (coeficientes, errores estándar, t, p-value, $R^2$) con
numpy, como la que da cualquier paquete estadístico.
"""

# %%
def ols(y, X, nombres):
    X = np.column_stack([np.ones(len(y)), X])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    residuos = y - X @ beta
    n, k = X.shape
    sigma2 = residuos @ residuos / (n - k)
    ee = np.sqrt(np.diag(sigma2 * np.linalg.inv(X.T @ X)))
    t = beta / ee
    salida = pd.DataFrame({'coef': beta, 'error est.': ee, 't': t,
                           'p-value': 2 * stats.t.sf(np.abs(t), n - k)},
                          index=['Intercepto', *nombres])
    r2 = 1 - residuos @ residuos / ((y - y.mean()) @ (y - y.mean()))
    return salida, r2, 1 - (1 - r2) * (n - 1) / (n - k)

# Pasajeros de una aerolínea según PIB, precio del boleto y una variable irrelevante
m = 80
pib = rng.normal(3, 1, m)
precio = rng.normal(250, 30, m)
irrelevante = rng.normal(0, 1, m)
pasajeros = 1_000 + 120 * pib - 2.5 * precio + rng.normal(0, 60, m)

salida, r2, r2_aj = ols(pasajeros, np.column_stack([pib, precio, irrelevante]),
                        ['PIB', 'Precio', 'Irrelevante'])
print(f'R² = {r2:.3f}   R² ajustado = {r2_aj:.3f}')
salida.round(4)

# %% [markdown]
"""
La variable irrelevante tiene un p-value alto: no aporta. El $R^2$ ajustado penaliza agregar
variables que no explican nada.

## Ejercicios

Modelo de la sesión 4: $\hat Y = 500 + 4.2 X_1 - 15.5 X_2$ (ventas de autos, publicidad en miles,
tasa en %). p-values: publicidad 0.03, tasa 0.20.

**Ejercicio 1.** ¿Cuántas unidades predice con $X_1 = 100$ y $X_2 = 5$?
"""

# %%
prediccion = None  # ← tu cálculo aquí

# %%
comprobar('s16.1', prediccion)

# %% [solucion]
prediccion = 500 + 4.2 * 100 - 15.5 * 5

# %% [markdown]
"""
**Ejercicio 2.** Con un nivel de significancia de 5 %, ¿cuáles coeficientes son
significativos? Responde `[publicidad, tasa]` con `True` o `False`.
"""

# %%
significativos = None  # ← tu cálculo aquí

# %%
comprobar('s16.2', significativos)

# %% [solucion]
significativos = [0.03 < 0.05, 0.20 < 0.05]

# %% [markdown]
"""
**Ejercicio 3.** Calcula el estadístico $t$ de la prueba $H_0: \mu = 0$ para estos
rendimientos mensuales de un fondo.
"""

# %%
rend_fondo = np.array([0.021, -0.008, 0.015, 0.032, -0.012, 0.009, 0.018, 0.004, -0.003, 0.026, 0.011, -0.006])

t_fondo = None  # ← tu cálculo aquí

# %%
comprobar('s16.3', t_fondo)

# %% [solucion]
t_fondo = rend_fondo.mean() / (rend_fondo.std(ddof=1) / np.sqrt(len(rend_fondo)))

# %% [markdown]
"""
**Ejercicio 4.** Estima la beta de esta acción respecto al mercado (pendiente de la regresión).
"""

# %%
r_mercado = np.array([0.02, -0.03, 0.015, 0.04, -0.01, 0.025, -0.02, 0.01])
r_accion = np.array([0.031, -0.042, 0.018, 0.055, -0.009, 0.036, -0.028, 0.017])

beta_accion = None  # ← tu cálculo aquí

# %%
comprobar('s16.4', beta_accion)

# %% [solucion]
beta_accion = stats.linregress(r_mercado, r_accion).slope
