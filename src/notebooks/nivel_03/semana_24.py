# %% [markdown]
"""
# Semana 24 · Costo de capital: WACC, costo de la deuda y CAPM

Temas: costo del patrimonio con CAPM, la línea del mercado de valores (SML), costo de la deuda
después de impuestos, pesos a valor de mercado, beta apalancada y desapalancada, y por qué no
se debe usar un único WACC para todos los proyectos.
"""

# %% [markdown]
"""
## 1. CAPM y la línea del mercado de valores

$$r_e = r_f + \beta\,(E[R_m] - r_f)$$

Todo activo correctamente valuado está **sobre** la SML. Si está por encima, ofrece más
rendimiento del que su riesgo exige (está barato).
"""

# %%
def capm(rf, beta, prima):
    return rf + beta * prima

rf, prima = 0.04, 0.055
activos = pd.DataFrame({'beta': [0.6, 1.0, 1.3, 1.8], 'esperado': [0.085, 0.095, 0.105, 0.150]},
                       index=['Eléctrica', 'Índice', 'Banco', 'Tecnológica'])
activos['requerido (CAPM)'] = capm(rf, activos['beta'], prima)
activos['alfa'] = activos['esperado'] - activos['requerido (CAPM)']

betas = np.linspace(0, 2, 50)
fig, ax = plt.subplots()
ax.plot(betas, capm(rf, betas, prima) * 100, label='SML')
for nombre, fila in activos.iterrows():
    ax.scatter(fila['beta'], fila['esperado'] * 100, zorder=3)
    ax.annotate(nombre, (fila['beta'], fila['esperado'] * 100), xytext=(5, 5), textcoords='offset points')
ax.set_title('Línea del mercado de valores')
limpiar(ax, 'Beta', 'Rendimiento (%)')
plt.show()
activos.style.format({'beta': '{:.2f}', 'esperado': '{:.2%}', 'requerido (CAPM)': '{:.2%}', 'alfa': '{:+.2%}'})

# %% [markdown]
"""
## 2. Estimar la beta con datos

La beta es la pendiente de la regresión de los rendimientos de la acción contra los del
mercado (semana 16). Con datos semanales de 2 años:
"""

# %%
rng = np.random.default_rng(24)
mercado = rng.normal(0.0015, 0.022, 104)
accion = 0.0005 + 1.25 * mercado + rng.normal(0, 0.025, 104)
beta_estimada = np.cov(accion, mercado)[0, 1] / np.var(mercado, ddof=1)
ee = np.std(accion - beta_estimada * mercado, ddof=2) / (np.std(mercado, ddof=1) * np.sqrt(104))
print(f'β = {beta_estimada:.3f}  (IC 95 %: {beta_estimada - 1.96 * ee:.2f} a {beta_estimada + 1.96 * ee:.2f})')

# %% [markdown]
"""
El intervalo es amplio: por eso en la práctica se usan betas **sectoriales** (promedio de
varias empresas), desapalancadas y vueltas a apalancar con la estructura de la empresa.

## 3. Beta desapalancada y reapalancada (Hamada)

$$\beta_U = \frac{\beta_L}{1 + (1 - t)D/E} \qquad \beta_L = \beta_U\left[1 + (1 - t)\frac{D}{E}\right]$$
"""

# %%
def desapalancar(beta_l, d_e, t):
    return beta_l / (1 + (1 - t) * d_e)

def apalancar(beta_u, d_e, t):
    return beta_u * (1 + (1 - t) * d_e)

comparables = pd.DataFrame({'beta': [1.15, 0.95, 1.30], 'D/E': [0.60, 0.25, 0.90]},
                           index=['Comparable A', 'Comparable B', 'Comparable C'])
comparables['beta U'] = desapalancar(comparables['beta'], comparables['D/E'], 0.30)
beta_u = comparables['beta U'].mean()
print(comparables.round(3))
print(f'\nBeta desapalancada del sector: {beta_u:.3f}')
print(f'Reapalancada con D/E = 0.40: {apalancar(beta_u, 0.40, 0.30):.3f}')

# %% [markdown]
"""
## 4. El WACC

$$WACC = \frac{E}{V} r_e + \frac{D}{V} r_d (1 - t)$$

Los pesos se calculan con **valores de mercado**, no de libros.
"""

# %%
def wacc(e, d, re, rd, t):
    v = e + d
    return e / v * re + d / v * rd * (1 - t)

# El WACC frente a la estructura de capital (con re y rd que suben con el apalancamiento)
d_v = np.linspace(0, 0.8, 81)
d_e = d_v / (1 - d_v)
re = capm(0.04, apalancar(0.9, d_e, 0.30), 0.055)
rd = 0.05 + 0.10 * np.maximum(d_v - 0.3, 0) ** 2 * 4         # el spread sube con el riesgo
w = d_v * rd * (1 - 0.30) + (1 - d_v) * re

fig, ax = plt.subplots()
ax.plot(d_v * 100, re * 100, label='Costo del patrimonio')
ax.plot(d_v * 100, rd * (1 - 0.30) * 100, label='Costo de la deuda (neto)')
ax.plot(d_v * 100, w * 100, linewidth=3, label='WACC')
ax.scatter([d_v[w.argmin()] * 100], [w.min() * 100], color='black', zorder=3)
ax.set_title(f'WACC mínimo con D/V ≈ {d_v[w.argmin()]:.0%}')
limpiar(ax, 'Deuda / Valor (%)', 'Costo (%)')
plt.show()

# %% [markdown]
"""
## 5. Un solo WACC para toda la empresa: el error

Una empresa con WACC de 9 % evalúa proyectos de riesgo muy distinto. Si usa el mismo WACC para
todos, acepta proyectos riesgosos malos y rechaza proyectos seguros buenos.
"""

# %%
proyectos = pd.DataFrame({'TIR': [0.085, 0.10, 0.115, 0.13], 'beta del proyecto': [0.5, 0.9, 1.3, 1.9]},
                         index=['Red eléctrica', 'Expansión base', 'Nuevo mercado', 'Cripto'])
proyectos['tasa correcta'] = capm(0.04, proyectos['beta del proyecto'], 0.055)
proyectos['con WACC único 9 %'] = np.where(proyectos['TIR'] > 0.09, 'acepta', 'rechaza')
proyectos['con su propia tasa'] = np.where(proyectos['TIR'] > proyectos['tasa correcta'], 'acepta', 'rechaza')
proyectos

# %% [markdown]
"""
## Ejercicios

GoldRush Inc. (sesión 4): $r_f = 3.5\%$, $\beta = 1.1$, prima de mercado 5.5 %, $r_d = 7\%$
antes de impuestos, impuestos 30 %, $E = 400$ y $D = 200$ millones.

**Ejercicio 1.** Calcula el costo del patrimonio con CAPM.
"""

# %%
re_goldrush = None  # ← tu cálculo aquí

# %%
comprobar('s24.1', re_goldrush)

# %% [solucion]
re_goldrush = capm(0.035, 1.1, 0.055)

# %% [markdown]
"""
**Ejercicio 2.** Calcula el costo de la deuda después de impuestos.
"""

# %%
rd_neto = None  # ← tu cálculo aquí

# %%
comprobar('s24.2', rd_neto)

# %% [solucion]
rd_neto = 0.07 * (1 - 0.30)

# %% [markdown]
"""
**Ejercicio 3.** Calcula el WACC.
"""

# %%
wacc_goldrush = None  # ← tu cálculo aquí

# %%
comprobar('s24.3', wacc_goldrush)

# %% [solucion]
wacc_goldrush = wacc(400, 200, re_goldrush, 0.07, 0.30)

# %% [markdown]
"""
**Ejercicio 4.** Desapalanca la beta de GoldRush (con su $D/E$ y su tasa de impuestos).
"""

# %%
beta_u_goldrush = None  # ← tu cálculo aquí

# %%
comprobar('s24.4', beta_u_goldrush)

# %% [solucion]
beta_u_goldrush = desapalancar(1.1, 200 / 400, 0.30)
