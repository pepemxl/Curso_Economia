# %% [markdown]
"""
# Semana 38 · Valuación relativa: múltiplos y comparables

Temas: calcular P/E, EV/EBITDA, EV/Ventas y P/VL desde los datos crudos; estadísticos de la
tabla de comparables; valuación implícita y *football field*; múltiplos justificados por
fundamentales (P/E de Gordon, PEG).
"""

# %% [markdown]
"""
## 1. La tabla de comparables

Partimos de datos de mercado y contables, y calculamos los múltiplos. Recuerda la regla: los
múltiplos de **EV** van con métricas de **toda la firma** (EBITDA, ventas); los de **precio**,
con métricas del **accionista** (utilidad, valor en libros).
"""

# %%
comps = pd.DataFrame({
    'precio': [42.0, 65.0, 18.5, 120.0, 33.0],
    'acciones': [500, 300, 1_200, 150, 700],
    'deuda neta': [4_000, 2_500, 9_000, 1_000, 3_000],
    'ventas': [30_000, 21_000, 40_000, 15_000, 22_000],
    'EBITDA': [4_200, 3_300, 5_200, 2_700, 3_100],
    'utilidad neta': [1_500, 1_250, 1_400, 1_300, 1_050],
    'valor en libros': [9_000, 7_500, 11_000, 6_000, 8_000],
    'crecimiento esperado': [0.06, 0.09, 0.03, 0.14, 0.05],
}, index=['AutoNorte', 'MotorSur', 'GranRueda', 'EléctricaX', 'PiezasMx'])

comps['market cap'] = comps['precio'] * comps['acciones']
comps['EV'] = comps['market cap'] + comps['deuda neta']
multiplos = pd.DataFrame({
    'P/E': comps['market cap'] / comps['utilidad neta'],
    'EV/EBITDA': comps['EV'] / comps['EBITDA'],
    'EV/Ventas': comps['EV'] / comps['ventas'],
    'P/VL': comps['market cap'] / comps['valor en libros'],
})
multiplos.loc['Media'] = multiplos.mean()
multiplos.loc['Mediana'] = multiplos.iloc[:5].median()
multiplos.round(2)

# %% [markdown]
"""
Se usa más la **mediana** que la media: un solo comparable atípico (EléctricaX, con su
crecimiento) mueve mucho el promedio.

## 2. Valuación implícita de la empresa objetivo
"""

# %%
objetivo = {'EBITDA': 2_000, 'ventas': 14_000, 'utilidad neta': 700, 'valor en libros': 4_800,
            'deuda neta': 2_200, 'acciones': 250}
med = multiplos.loc['Mediana']
q1, q3 = multiplos.iloc[:5].quantile(0.25), multiplos.iloc[:5].quantile(0.75)

def precio_implicito(valor_mult, nombre):
    if nombre.startswith('EV'):
        base = objetivo['EBITDA'] if nombre == 'EV/EBITDA' else objetivo['ventas']
        return (valor_mult * base - objetivo['deuda neta']) / objetivo['acciones']
    base = objetivo['utilidad neta'] if nombre == 'P/E' else objetivo['valor en libros']
    return valor_mult * base / objetivo['acciones']

rango = pd.DataFrame({
    'bajo (Q1)': [precio_implicito(q1[m], m) for m in med.index],
    'mediana': [precio_implicito(med[m], m) for m in med.index],
    'alto (Q3)': [precio_implicito(q3[m], m) for m in med.index],
}, index=med.index)
rango.round(2)

# %% [markdown]
"""
### El *football field*

Muestra los rangos de valuación de cada método lado a lado frente al precio actual. Es la
gráfica estándar de un reporte de valuación.
"""

# %%
precio_actual = 28.0
fig, ax = plt.subplots()
for i, (metodo, fila) in enumerate(rango.iterrows()):
    ax.barh(i, fila['alto (Q3)'] - fila['bajo (Q1)'], left=fila['bajo (Q1)'], color='#aec7e8')
    ax.plot(fila['mediana'], i, 'o', color='#1f77b4')
ax.axvline(precio_actual, color='#d62728', linestyle='--', label=f'Precio actual {precio_actual}')
ax.set_yticks(range(len(rango)), rango.index)
ax.set_title('Football field: rango de valor por acción')
limpiar(ax, 'Precio por acción', None)
plt.show()

# %% [markdown]
"""
## 3. ¿Barato o justificado? Múltiplos y fundamentales

Un P/E bajo puede ser una ganga o reflejar bajo crecimiento o alto riesgo. Con el modelo de
Gordon, el P/E **justificado** es:

$$\frac{P}{E} = \frac{\text{payout}\,(1 + g)}{r - g}$$

Y el **PEG** = (P/E) / (crecimiento en %) normaliza por crecimiento.
"""

# %%
def pe_justificado(payout, g, r):
    return payout * (1 + g) / (r - g)

analisis = pd.DataFrame({
    'P/E': multiplos['P/E'].iloc[:5],
    'crecimiento': comps['crecimiento esperado'],
})
analisis['PEG'] = analisis['P/E'] / (analisis['crecimiento'] * 100)
analisis['P/E justificado'] = pe_justificado(0.40, analisis['crecimiento'], 0.11)
analisis['P/E / justificado'] = analisis['P/E'] / analisis['P/E justificado']
analisis.round(2)

# %%
fig, ax = plt.subplots()
ax.scatter(analisis['crecimiento'] * 100, analisis['P/E'])
for nombre, fila in analisis.iterrows():
    ax.annotate(nombre, (fila['crecimiento'] * 100, fila['P/E']), xytext=(5, 5), textcoords='offset points')
pendiente, intercepto = np.polyfit(analisis['crecimiento'] * 100, analisis['P/E'], 1)
xs = np.linspace(2, 15, 10)
ax.plot(xs, intercepto + pendiente * xs, '--', color='gray', label='Tendencia del sector')
ax.set_title('P/E frente a crecimiento: las de abajo de la línea están "baratas"')
limpiar(ax, 'Crecimiento esperado (%)', 'P/E')
plt.show()

# %% [markdown]
"""
## Ejercicios

**Ejercicio 1.** Valúa la empresa objetivo de la sección 2 con la **mediana** de EV/EBITDA de
los comparables: ¿cuál es su *enterprise value*?
"""

# %%
ev_objetivo = None  # ← tu cálculo aquí

# %%
comprobar('s38.1', ev_objetivo)

# %% [solucion]
ev_objetivo = multiplos.loc['Mediana', 'EV/EBITDA'] * objetivo['EBITDA']

# %% [markdown]
"""
**Ejercicio 2.** Con ese EV, ¿cuál es el precio implícito por acción?
"""

# %%
precio_ev_ebitda = None  # ← tu cálculo aquí

# %%
comprobar('s38.2', precio_ev_ebitda)

# %% [solucion]
precio_ev_ebitda = (ev_objetivo - objetivo['deuda neta']) / objetivo['acciones']

# %% [markdown]
"""
**Ejercicio 3.** Empresas de la sesión 4: B (SaaS) P/E 25 y crece 40 %; C (banco) P/E 10 y
crece 5 %; D (supermercado) P/E 8 y crece 3 %. ¿Cuál tiene el **PEG más bajo**? Responde
`'B'`, `'C'` o `'D'`.
"""

# %%
peg_mas_bajo = None  # ← tu cálculo aquí

# %%
comprobar('s38.3', peg_mas_bajo)

# %% [solucion]
peg = pd.Series({'B': 25 / 40, 'C': 10 / 5, 'D': 8 / 3})
peg_mas_bajo = peg.idxmin()

# %% [markdown]
"""
**Ejercicio 4.** ¿Cuál es el P/E justificado de un banco maduro que reparte 60 % de sus
utilidades, crece 5 % y tiene un costo del patrimonio de 12 %?
"""

# %%
pe_banco = None  # ← tu cálculo aquí

# %%
comprobar('s38.4', pe_banco)

# %% [solucion]
pe_banco = pe_justificado(0.60, 0.05, 0.12)
