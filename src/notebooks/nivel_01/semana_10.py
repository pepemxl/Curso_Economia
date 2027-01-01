# %% [markdown]
"""
# Semana 10 · Repaso integrador: de la macroeconomía al análisis financiero

Temas: cómo llegan las tasas, la inflación y el ciclo a los estados financieros; crecimiento
nominal frente a real; días de cobro (DSO), calidad del beneficio y banderas rojas.
"""

# %% [markdown]
"""
## 1. De la macro a una empresa concreta

Construimos una empresa sencilla y la sometemos a tres choques macro. Cada choque toca líneas
distintas del Estado de Resultados.
"""

# %%
def empresa(ventas=1_000, margen_bruto=0.40, gastos_fijos=200, deuda=550, tasa=0.02,
            impuestos=0.30, crec_ventas=0.0, inflacion_costos=0.0):
    ventas = ventas * (1 + crec_ventas)
    costo = ventas * (1 - margen_bruto) * (1 + inflacion_costos)
    ebit = ventas - costo - gastos_fijos * (1 + inflacion_costos)
    intereses = deuda * tasa
    un = (ebit - intereses) * (1 - impuestos)
    return pd.Series({'Ventas': ventas, 'EBIT': ebit, 'Intereses': intereses,
                      'Utilidad neta': un, 'Cobertura': ebit / intereses})

escenarios = pd.DataFrame({
    'Base': empresa(),
    'Tasas 2% → 8%': empresa(tasa=0.08),
    'Inflación de costos 10%': empresa(inflacion_costos=0.10),
    'Recesión (ventas −15%)': empresa(crec_ventas=-0.15),
    'Todo junto': empresa(tasa=0.08, inflacion_costos=0.10, crec_ventas=-0.15),
}).T
escenarios.round(1)

# %% [markdown]
"""
## 2. Crecimiento nominal frente a real

Si las ventas crecen 28 % pero los precios subieron 10 %, el crecimiento en **volumen** es:

$$g_{real} = \frac{1 + g_{nominal}}{1 + \pi} - 1$$
"""

# %%
def crecimiento_real(g_nominal, inflacion):
    return (1 + g_nominal) / (1 + inflacion) - 1

for g, pi in [(0.28, 0.10), (0.05, 0.07), (0.12, 0.04)]:
    print(f'Nominal {g:.0%}, inflación {pi:.0%} -> real {crecimiento_real(g, pi):+.2%}')

# %% [markdown]
"""
## 3. Diagnóstico con los tres estados

La empresa de la sesión 3 crece rápido en ventas y utilidades, pero... ¿genera efectivo?
"""

# %%
datos = pd.DataFrame({
    'Ventas': [1_000, 1_250, 1_600],
    'Utilidad neta': [80, 110, 160],
    'Cuentas por cobrar': [120, 190, 340],
    'Inventario': [150, 210, 330],
    'Cuentas por pagar': [100, 115, 125],
    'CFO': [95, 60, -40],
    'CapEx': [50, 60, 70],
    'Deuda total': [300, 380, 550],
}, index=[2023, 2024, 2025])

indicadores = pd.DataFrame({
    'DSO (días)': datos['Cuentas por cobrar'] / datos['Ventas'] * 365,
    'Calidad (CFO/UN)': datos['CFO'] / datos['Utilidad neta'],
    'FCF': datos['CFO'] - datos['CapEx'],
    'Deuda/Ventas': datos['Deuda total'] / datos['Ventas'],
})
crecimiento = (datos.loc[2025] / datos.loc[2023] - 1).drop(['CFO'])
display(indicadores.round(2))
crecimiento.map(pct)

# %%
fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
datos[['Utilidad neta', 'CFO']].plot(ax=axes[0], marker='o')
axes[0].axhline(0, color='black', linewidth=0.8)
axes[0].set_title('Utilidad crece, el efectivo cae')
limpiar(axes[0], None, '$')
indicadores['DSO (días)'].plot(ax=axes[1], marker='o', color='#d62728')
axes[1].set_title('Días de cobro')
limpiar(axes[1], None, 'Días', leyenda=False)
plt.show()

# %% [markdown]
"""
## 4. Un checklist de banderas rojas

Convertimos el criterio del analista en reglas explícitas. No sustituyen al análisis, pero
sirven para no olvidar nada.
"""

# %%
def banderas(datos, indicadores):
    ultimo, primero = datos.index[-1], datos.index[0]
    reglas = {
        'CFO negativo con utilidad positiva':
            datos.loc[ultimo, 'CFO'] < 0 < datos.loc[ultimo, 'Utilidad neta'],
        'Cuentas por cobrar crecen más que las ventas':
            datos.loc[ultimo, 'Cuentas por cobrar'] / datos.loc[primero, 'Cuentas por cobrar']
            > datos.loc[ultimo, 'Ventas'] / datos.loc[primero, 'Ventas'],
        'Inventario crece más que las ventas':
            datos.loc[ultimo, 'Inventario'] / datos.loc[primero, 'Inventario']
            > datos.loc[ultimo, 'Ventas'] / datos.loc[primero, 'Ventas'],
        'Calidad del beneficio < 0.8': indicadores.loc[ultimo, 'Calidad (CFO/UN)'] < 0.8,
        'FCF negativo': indicadores.loc[ultimo, 'FCF'] < 0,
        'Deuda crece más rápido que las ventas':
            datos.loc[ultimo, 'Deuda total'] / datos.loc[primero, 'Deuda total']
            > datos.loc[ultimo, 'Ventas'] / datos.loc[primero, 'Ventas'],
    }
    return pd.Series(reglas).map({True: '🚩', False: '✔'})

banderas(datos, indicadores)

# %% [markdown]
"""
## Ejercicios

**Ejercicio 1.** Calcula el DSO (días de cobro) de 2025 de la empresa de la sección 3.
"""

# %%
dso_2025 = None  # ← tu cálculo aquí

# %%
comprobar('s10.1', dso_2025)

# %% [solucion]
dso_2025 = 340 / 1_600 * 365

# %% [markdown]
"""
**Ejercicio 2.** Su deuda de 550 es a tasa flotante y el banco central sube la tasa de 2 % a
8 %. ¿Cuánto aumenta el gasto anual por intereses?
"""

# %%
aumento_intereses = None  # ← tu cálculo aquí

# %%
comprobar('s10.2', aumento_intereses)

# %% [solucion]
aumento_intereses = 550 * (0.08 - 0.02)

# %% [markdown]
"""
**Ejercicio 3.** Las ventas pasaron de 1,250 a 1,600 en un año con inflación de 10 %. ¿Cuál fue
el crecimiento real?
"""

# %%
g_real = None  # ← tu cálculo aquí

# %%
comprobar('s10.3', g_real)

# %% [solucion]
g_real = crecimiento_real(1_600 / 1_250 - 1, 0.10)

# %% [markdown]
"""
**Ejercicio 4.** ¿Cuántas banderas rojas (🚩) levanta el checklist para esta empresa?
Responde con un número entero.
"""

# %%
n_banderas = None  # ← tu cálculo aquí

# %%
comprobar('s10.4', n_banderas)

# %% [solucion]
n_banderas = int((banderas(datos, indicadores) == '🚩').sum())
