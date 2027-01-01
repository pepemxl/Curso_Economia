# %% [markdown]
"""
# Semana 8 · Estado de Resultados y Balance General

Temas: las líneas del Estado de Resultados (utilidad bruta, EBIT, EBT, neta), márgenes,
estructura del Balance General, ganancias retenidas y el efecto del apalancamiento en el ROE.
"""

# %% [markdown]
"""
## 1. El Estado de Resultados en cascada

Cada línea responde una pregunta distinta: la **utilidad bruta** mide el negocio básico, el
**EBIT** la operación completa, el **EBT** agrega el costo de la deuda y la **utilidad neta** es
lo que queda para los accionistas.
"""

# %%
def estado_resultados(ventas, costo_ventas, gastos_operativos, intereses, tasa_impuestos):
    ub = ventas - costo_ventas
    ebit = ub - gastos_operativos
    ebt = ebit - intereses
    impuestos = max(ebt, 0) * tasa_impuestos
    un = ebt - impuestos
    return pd.Series({
        'Ventas': ventas, '(−) Costo de ventas': -costo_ventas, 'Utilidad bruta': ub,
        '(−) Gastos operativos': -gastos_operativos, 'EBIT': ebit,
        '(−) Intereses': -intereses, 'EBT': ebt,
        '(−) Impuestos': -impuestos, 'Utilidad neta': un,
    })

er = estado_resultados(1_000, 600, 150, 20, 0.30)       # sesión 3
margenes = er[['Utilidad bruta', 'EBIT', 'Utilidad neta']] / er['Ventas']
display(er.to_frame('Monto'))
margenes.map(pct)

# %% [markdown]
"""
### Una cascada visual

Un gráfico de cascada (*waterfall*) muestra cómo se "consumen" las ventas línea por línea.
"""

# %%
pasos = er[['Ventas', '(−) Costo de ventas', '(−) Gastos operativos', '(−) Intereses', '(−) Impuestos']]
base = np.concatenate([[0], pasos.cumsum().values[:-1]])
colores = ['#1f77b4'] + ['#d62728'] * (len(pasos) - 1)

fig, ax = plt.subplots()
ax.bar(pasos.index, pasos.values, bottom=base, color=colores)
ax.bar(['Utilidad neta'], [er['Utilidad neta']], color='#2ca02c')
ax.tick_params(axis='x', rotation=30)
ax.set_title('De las ventas a la utilidad neta')
limpiar(ax, None, '$', leyenda=False)
plt.show()

# %% [markdown]
"""
## 2. El Balance General

$$\text{Activo} = \text{Pasivo} + \text{Patrimonio}$$

Las ganancias retenidas conectan ambos estados:

$$GR_{final} = GR_{inicial} + \text{Utilidad neta} - \text{Dividendos}$$
"""

# %%
gr_final = 139 + er['Utilidad neta'] - 0
balance = pd.DataFrame([
    ('Activo', 'Efectivo', 50), ('Activo', 'Cuentas por cobrar', 100),
    ('Activo', 'Inventario', 80), ('Activo', 'Edificios y equipos', 400),
    ('Pasivo', 'Cuentas por pagar', 30), ('Pasivo', 'Deuda a largo plazo', 200),
    ('Patrimonio', 'Capital social', 100), ('Patrimonio', 'Ganancias retenidas', gr_final),
], columns=['grupo', 'cuenta', 'monto'])

totales = balance.groupby('grupo')['monto'].sum()
print(totales)
print('¿Cuadra?', np.isclose(totales['Activo'], totales['Pasivo'] + totales['Patrimonio']))

# %% [markdown]
"""
## 3. El mismo negocio con y sin deuda

AlphaTech y BetaTech tienen las mismas ventas y el mismo EBIT; BetaTech se financia con más
deuda. El apalancamiento **amplifica** el rendimiento del accionista... y también su riesgo.
"""

# %%
def roe(ebit, deuda, patrimonio, tasa_deuda=0.10, tasa_impuestos=0.30):
    un = (ebit - deuda * tasa_deuda) * (1 - tasa_impuestos)
    return un / patrimonio

empresas = pd.DataFrame({'deuda': [200, 500], 'patrimonio': [400, 100]}, index=['AlphaTech', 'BetaTech'])
for ebit in [250, 150, 60]:
    empresas[f'ROE con EBIT {ebit}'] = [roe(ebit, d, e) for d, e in zip(empresas['deuda'], empresas['patrimonio'])]
empresas.style.format({c: '{:.1%}' for c in empresas.columns if c.startswith('ROE')})

# %% [markdown]
"""
Cuando el EBIT cae, el ROE de BetaTech se desploma mucho más rápido: los intereses son un
**costo fijo** que no baja con las ventas.

## Ejercicios

BlueOcean S.A. (sesión 4): ventas 2,000; costo de ventas 1,200; marketing 150; sueldos
administrativos 250; depreciación 50; intereses 40; impuestos 25 %; dividendos 30; ganancias
retenidas iniciales 200.

**Ejercicio 1.** Calcula la utilidad neta.
"""

# %%
un_blueocean = None  # ← tu cálculo aquí

# %%
comprobar('s08.1', un_blueocean)

# %% [solucion]
er_bo = estado_resultados(2_000, 1_200, 150 + 250 + 50, 40, 0.25)
un_blueocean = er_bo['Utilidad neta']

# %% [markdown]
"""
**Ejercicio 2.** ¿Cuál es el saldo final de ganancias retenidas?
"""

# %%
gr_blueocean = None  # ← tu cálculo aquí

# %%
comprobar('s08.2', gr_blueocean)

# %% [solucion]
gr_blueocean = 200 + un_blueocean - 30

# %% [markdown]
"""
**Ejercicio 3.** Calcula el margen EBIT y el margen neto de BlueOcean: `[margen_ebit, margen_neto]`.
"""

# %%
margenes_bo = None  # ← tu cálculo aquí

# %%
comprobar('s08.3', margenes_bo)

# %% [solucion]
margenes_bo = [er_bo['EBIT'] / 2_000, er_bo['Utilidad neta'] / 2_000]

# %% [markdown]
"""
**Ejercicio 4.** Con la función `roe` (tasa de deuda 10 %, impuestos 30 %), ¿cuál es el ROE de
BetaTech si su EBIT cae a 80?
"""

# %%
roe_beta = None  # ← tu cálculo aquí

# %%
comprobar('s08.4', roe_beta)

# %% [solucion]
roe_beta = roe(80, 500, 100)
