# %% [markdown]
"""
# Semana 4 · Medición de la economía: PIB, inflación y desempleo

Temas: PIB por el gasto, PIB nominal vs. real, deflactor, IPC e inflación, tasa de desempleo y
participación, curva de Phillips.
"""

# %% [markdown]
"""
## 1. El PIB por el lado del gasto

$$PIB = C + I + G + (X - M)$$

Cada componente se puede analizar por su peso en el total. Datos ilustrativos (miles de millones):
"""

# %%
componentes = pd.Series({'Consumo (C)': 16_500, 'Inversión (I)': 5_200, 'Gobierno (G)': 3_900,
                         'Exportaciones (X)': 7_100, 'Importaciones (M)': -7_600})
pib = componentes.sum()
print(f'PIB = {pib:,.0f}')
(componentes / pib).map(pct)

# %% [markdown]
"""
## 2. PIB nominal vs. PIB real

El PIB **nominal** valora la producción a precios de cada año; el **real**, a precios de un año
base. La diferencia aísla cuánto del crecimiento es producción y cuánto es inflación. Datos de
MacroLandia (sesión 3):
"""

# %%
datos = pd.DataFrame({
    'año': [2010, 2010, 2020, 2020],
    'bien': ['Manzanas', 'Computadoras', 'Manzanas', 'Computadoras'],
    'cantidad': [100, 10, 120, 12],
    'precio': [1, 100, 2, 150],
})
precio_base = datos[datos['año'] == 2010].set_index('bien')['precio']

datos['nominal'] = datos['cantidad'] * datos['precio']
datos['real'] = datos['cantidad'] * datos['bien'].map(precio_base)
resumen = datos.groupby('año')[['nominal', 'real']].sum()
resumen['deflactor'] = resumen['nominal'] / resumen['real'] * 100
resumen

# %%
crec_nominal = resumen['nominal'].pct_change().iloc[-1]
crec_real = resumen['real'].pct_change().iloc[-1]
inflacion = resumen['deflactor'].pct_change().iloc[-1]
print(f'Crecimiento nominal: {pct(crec_nominal)}')
print(f'Crecimiento real:    {pct(crec_real)}')
print(f'Inflación (deflactor): {pct(inflacion)}')
print(f'Comprobación: (1+real)(1+inflación) - 1 = {pct((1 + crec_real) * (1 + inflacion) - 1)}')

# %% [markdown]
"""
## 3. Índice de precios al consumidor (IPC)

El IPC fija una **canasta** y mide cuánto cuesta en cada periodo respecto al año base:

$$IPC_t = \frac{\text{Costo de la canasta en } t}{\text{Costo en el año base}} \times 100$$
"""

# %%
canasta = pd.DataFrame({'cantidad': [200, 5], 'p2010': [1, 100], 'p2020': [2, 150]},
                       index=['Manzanas', 'Computadoras'])
costo = canasta[['p2010', 'p2020']].mul(canasta['cantidad'], axis=0).sum()
ipc = costo / costo['p2010'] * 100
print(ipc.round(1))
print(f'Inflación IPC 2010-2020: {pct(ipc["p2020"] / ipc["p2010"] - 1, 1)}')

# %% [markdown]
"""
El IPC (64.3 %) y el deflactor (54.5 %) no coinciden: el IPC usa una canasta **fija** de
consumo, el deflactor usa **todo** lo que se produce con ponderaciones del año corriente.

### Inflación mensual vs. anual

Una serie mensual de un índice permite calcular la inflación mensual, la anual y la anualizada.
"""

# %%
rng = np.random.default_rng(4)
meses = pd.period_range('2023-01', periods=24, freq='M')
indice = pd.Series(100 * np.cumprod(1 + rng.normal(0.004, 0.002, 24)), index=meses, name='INPC')

infl = pd.DataFrame({
    'INPC': indice,
    'mensual': indice.pct_change(),
    'anual': indice.pct_change(12),
})
infl['anualizada (mensual)'] = (1 + infl['mensual']) ** 12 - 1
infl.tail(6).round(4)

# %% [markdown]
"""
## 4. Desempleo y participación

$$u = \frac{\text{Desempleados}}{\text{Fuerza laboral}} \qquad
\text{Participación} = \frac{\text{Fuerza laboral}}{\text{Población en edad de trabajar}}$$
"""

# %%
def mercado_laboral(poblacion_et, ocupados, desempleados):
    fl = ocupados + desempleados
    return {'Fuerza laboral': fl, 'Inactivos': poblacion_et - fl,
            'Desempleo': desempleados / fl, 'Participación': fl / poblacion_et}

pd.Series(mercado_laboral(750_000, 480_000, 60_000))

# %% [markdown]
"""
Un **trabajador desalentado** deja de buscar empleo: sale de la fuerza laboral y la tasa de
desempleo *baja* aunque nadie encontró trabajo. Pruébalo: mueve 40,000 desempleados a inactivos.

## 5. La curva de Phillips

En el corto plazo suele observarse una relación inversa entre desempleo e inflación. Simulamos
datos con $\pi = \pi^e - \beta (u - u_n) + \varepsilon$ y estimamos la pendiente.
"""

# %%
rng = np.random.default_rng(5)
u = rng.uniform(0.03, 0.09, 40)
pi = 0.04 - 0.5 * (u - 0.05) + rng.normal(0, 0.004, 40)
beta, alfa = np.polyfit(u, pi, 1)

fig, ax = plt.subplots()
ax.scatter(u * 100, pi * 100, label='Observaciones')
xs = np.linspace(0.03, 0.09, 10)
ax.plot(xs * 100, (alfa + beta * xs) * 100, color='#d62728', label=f'Ajuste: pendiente {beta:.2f}')
ax.set_title('Curva de Phillips (datos simulados)')
limpiar(ax, 'Desempleo (%)', 'Inflación (%)')
plt.show()

# %% [markdown]
"""
## Ejercicios

Datos de la sesión 4: PIB nominal de 1,500 en 2023 y de 1,800 en 2024; el deflactor pasa de
100 a 120.

**Ejercicio 1.** Tasa de crecimiento del PIB nominal (como proporción).
"""

# %%
crec_nom = None  # ← tu cálculo aquí

# %%
comprobar('s04.1', crec_nom)

# %% [solucion]
crec_nom = 1_800 / 1_500 - 1

# %% [markdown]
"""
**Ejercicio 2.** PIB real de 2023 y de 2024: responde con `[real_2023, real_2024]`.
"""

# %%
reales = None  # ← tu cálculo aquí

# %%
comprobar('s04.2', reales)

# %% [solucion]
reales = [1_500 / 100 * 100, 1_800 / 120 * 100]

# %% [markdown]
"""
**Ejercicio 3.** Tasa de crecimiento real de la economía.
"""

# %%
crec_real_ej = None  # ← tu cálculo aquí

# %%
comprobar('s04.3', crec_real_ej)

# %% [solucion]
crec_real_ej = reales[1] / reales[0] - 1

# %% [markdown]
"""
**Ejercicio 4.** Un país tiene 2,000,000 de personas en edad de trabajar, 1,150,000 ocupadas y
86,000 desempleadas. Calcula la tasa de desempleo.
"""

# %%
tasa_desempleo = None  # ← tu cálculo aquí

# %%
comprobar('s04.4', tasa_desempleo)

# %% [solucion]
tasa_desempleo = mercado_laboral(2_000_000, 1_150_000, 86_000)['Desempleo']
