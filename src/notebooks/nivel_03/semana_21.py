# %% [markdown]
"""
# Semana 21 · Análisis de ratios financieros

Temas: los cuatro pilares (liquidez, solvencia, eficiencia y rentabilidad), benchmarking contra
el sector, y el mismo diagnóstico bajo estrés.
"""

# %% [markdown]
"""
## 1. Una función que calcula todos los ratios

Con los datos de los estados financieros en un diccionario, cada ratio es una línea. Tenerlos
en una función permite aplicarlos a muchas empresas o años a la vez.
"""

# %%
def ratios(d):
    return pd.Series({
        # Liquidez
        'Razón corriente': d['activo_corriente'] / d['pasivo_corriente'],
        'Prueba ácida': (d['activo_corriente'] - d['inventario']) / d['pasivo_corriente'],
        # Solvencia
        'Deuda / Patrimonio': d['deuda'] / d['patrimonio'],
        'Deuda / Activos': d['deuda'] / d['activos'],
        'Cobertura de intereses': d['ebit'] / d['intereses'],
        # Eficiencia
        'Rotación de activos': d['ventas'] / d['activos'],
        'Rotación de inventario': d['costo_ventas'] / d['inventario'],
        'Días de inventario': 365 * d['inventario'] / d['costo_ventas'],
        'Días de cobro (DSO)': 365 * d['cxc'] / d['ventas'],
        # Rentabilidad
        'Margen bruto': 1 - d['costo_ventas'] / d['ventas'],
        'Margen EBIT': d['ebit'] / d['ventas'],
        'Margen neto': d['utilidad_neta'] / d['ventas'],
        'ROA': d['utilidad_neta'] / d['activos'],
        'ROE': d['utilidad_neta'] / d['patrimonio'],
    })

techcorp = dict(ventas=5_000, costo_ventas=3_000, ebit=900, intereses=150, utilidad_neta=525,
                activo_corriente=1_800, inventario=600, cxc=700, pasivo_corriente=1_000,
                activos=6_000, deuda=2_500, patrimonio=3_000)
ratios(techcorp).round(3)

# %% [markdown]
"""
## 2. Benchmarking: un ratio solo no dice nada

Un margen neto de 10 % es excelente en un supermercado y mediocre en software. Comparamos contra
la mediana del sector y marcamos lo que se aleja más de 25 %.
"""

# %%
sector = pd.Series({
    'Razón corriente': 1.5, 'Prueba ácida': 1.0, 'Deuda / Patrimonio': 0.6, 'Cobertura de intereses': 8.0,
    'Rotación de activos': 0.9, 'Días de cobro (DSO)': 45, 'Margen neto': 0.12, 'ROA': 0.08, 'ROE': 0.15,
})
# En estos ratios "más alto" es peor
peor_si_alto = {'Deuda / Patrimonio', 'Días de cobro (DSO)'}

comp = pd.DataFrame({'TechCorp': ratios(techcorp)[sector.index], 'Sector': sector})
comp['Desvío'] = comp['TechCorp'] / comp['Sector'] - 1

def semaforo(fila):
    desvio = -fila['Desvío'] if fila.name in peor_si_alto else fila['Desvío']
    return '🟢' if desvio > 0.25 else '🔴' if desvio < -0.25 else '🟡'

comp['Lectura'] = comp.apply(semaforo, axis=1)
comp.round(3)

# %%
fig, ax = plt.subplots()
comp['Desvío'].sort_values().plot.barh(ax=ax, color=['#d62728' if v < 0 else '#2ca02c' for v in comp['Desvío'].sort_values()])
ax.axvline(0, color='black', linewidth=0.8)
ax.set_title('TechCorp frente a la mediana del sector')
limpiar(ax, 'Desvío relativo', None, leyenda=False)
plt.show()

# %% [markdown]
"""
## 3. El mismo diagnóstico bajo estrés

Recesión: ventas −20 % con costos de ventas proporcionales, los gastos operativos fijos se
mantienen y la tasa de interés sube 50 %. ¿Qué ratios se rompen primero?
"""

# %%
def estres(d, caida_ventas=0.20, alza_intereses=0.50, impuestos=0.30):
    s = dict(d)
    gastos_fijos = d['ventas'] - d['costo_ventas'] - d['ebit']
    s['ventas'] = d['ventas'] * (1 - caida_ventas)
    s['costo_ventas'] = d['costo_ventas'] * (1 - caida_ventas)
    s['ebit'] = s['ventas'] - s['costo_ventas'] - gastos_fijos
    s['intereses'] = d['intereses'] * (1 + alza_intereses)
    s['utilidad_neta'] = (s['ebit'] - s['intereses']) * (1 - impuestos)
    return s

pd.DataFrame({'Normal': ratios(techcorp), 'Estrés': ratios(estres(techcorp))}).loc[
    ['Cobertura de intereses', 'Margen EBIT', 'Margen neto', 'ROE']].round(3)

# %% [markdown]
"""
El apalancamiento operativo (gastos fijos) y el financiero (intereses) **amplifican** la caída:
las ventas bajan 20 %, pero la utilidad neta cae mucho más.

## Ejercicios

RetailMax (sesión 4, millones): ventas 2,000; costo de ventas 1,500; utilidad neta 50; activo
corriente 400 (inventario 200); pasivo corriente 300; activos 1,000; patrimonio 500; deuda 500;
EBIT 120; intereses 40.

Los datos ya están cargados en `retailmax` (las cuentas por cobrar no se dan; usamos 100).
"""

# %%
retailmax = dict(ventas=2_000, costo_ventas=1_500, ebit=120, intereses=40, utilidad_neta=50,
                 activo_corriente=400, inventario=200, cxc=100, pasivo_corriente=300,
                 activos=1_000, deuda=500, patrimonio=500)

# %% [markdown]
"""
**Ejercicio 1.** Calcula `[razón corriente, prueba ácida]`.
"""

# %%
liquidez = None  # ← tu cálculo aquí

# %%
comprobar('s21.1', liquidez)

# %% [solucion]
r = ratios(retailmax)
liquidez = [r['Razón corriente'], r['Prueba ácida']]

# %% [markdown]
"""
**Ejercicio 2.** Cobertura de intereses actual y si el gasto financiero se duplica:
`[cobertura actual, cobertura con intereses de 80]`.
"""

# %%
coberturas = None  # ← tu cálculo aquí

# %%
comprobar('s21.2', coberturas)

# %% [solucion]
coberturas = [120 / 40, 120 / 80]

# %% [markdown]
"""
**Ejercicio 3.** Calcula `[margen neto, ROA, ROE]`.
"""

# %%
rentabilidad = None  # ← tu cálculo aquí

# %%
comprobar('s21.3', rentabilidad)

# %% [solucion]
r = ratios(retailmax)
rentabilidad = [r['Margen neto'], r['ROA'], r['ROE']]

# %% [markdown]
"""
**Ejercicio 4.** ¿Cuántos días tarda RetailMax en vender su inventario?
"""

# %%
dias_inventario = None  # ← tu cálculo aquí

# %%
comprobar('s21.4', dias_inventario)

# %% [solucion]
dias_inventario = 365 * 200 / 1_500
