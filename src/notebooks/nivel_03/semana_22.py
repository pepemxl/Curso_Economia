# %% [markdown]
"""
# Semana 22 · Análisis DuPont, EBITDA y flujo de caja libre

Temas: descomposición del ROE en 3 y 5 factores, qué esconde el EBITDA, NOPAT, flujo de caja
libre de la firma (FCFF) y del accionista (FCFE).
"""

# %% [markdown]
"""
## 1. DuPont de tres factores

$$ROE = \underbrace{\frac{UN}{Ventas}}_{\text{margen}} \times
\underbrace{\frac{Ventas}{Activos}}_{\text{rotación}} \times
\underbrace{\frac{Activos}{Patrimonio}}_{\text{apalancamiento}}$$

Dos empresas con el **mismo ROE** pueden llegar a él por caminos opuestos.
"""

# %%
def dupont3(ventas, un, activos, patrimonio):
    return pd.Series({'Margen neto': un / ventas, 'Rotación': ventas / activos,
                      'Multiplicador': activos / patrimonio, 'ROE': un / patrimonio})

empresas = pd.DataFrame({
    'Lujo (margen)': dupont3(ventas=1_000, un=200, activos=1_600, patrimonio=1_000),
    'Supermercado (rotación)': dupont3(ventas=8_000, un=160, activos=2_000, patrimonio=1_000),
    'Banco (apalancamiento)': dupont3(ventas=500, un=100, activos=10_000, patrimonio=500),
})
empresas.round(3)

# %% [markdown]
"""
## 2. DuPont de cinco factores

Separa el margen neto en tres partes: la **carga fiscal**, la **carga financiera** y el
**margen operativo**:

$$ROE = \frac{UN}{EBT} \times \frac{EBT}{EBIT} \times \frac{EBIT}{Ventas} \times
\frac{Ventas}{Activos} \times \frac{Activos}{Patrimonio}$$
"""

# %%
def dupont5(ventas, ebit, intereses, tasa_impuestos, activos, patrimonio):
    ebt = ebit - intereses
    un = ebt * (1 - tasa_impuestos)
    f = pd.Series({
        'Carga fiscal (UN/EBT)': un / ebt,
        'Carga financiera (EBT/EBIT)': ebt / ebit,
        'Margen operativo (EBIT/Ventas)': ebit / ventas,
        'Rotación (Ventas/Activos)': ventas / activos,
        'Multiplicador (Activos/Patrimonio)': activos / patrimonio,
    })
    f['ROE'] = f.prod()
    return f

anio_1 = dupont5(ventas=4_000, ebit=600, intereses=60, tasa_impuestos=0.30, activos=3_000, patrimonio=1_500)
anio_2 = dupont5(ventas=4_200, ebit=546, intereses=150, tasa_impuestos=0.30, activos=3_800, patrimonio=1_300)
dupont = pd.DataFrame({'Año 1': anio_1, 'Año 2': anio_2})
dupont['Cambio'] = dupont['Año 2'] / dupont['Año 1'] - 1
dupont.round(4)

# %% [markdown]
"""
El ROE casi no cambió... pero la *calidad* sí: el margen operativo y la rotación empeoraron y lo
compensó un mayor apalancamiento. Un ROE que se sostiene con deuda es más frágil.

## 3. Del EBITDA al flujo de caja libre

$$NOPAT = EBIT(1 - t)$$
$$FCFF = NOPAT + D\&A - CapEx - \Delta CTN$$
$$FCFE = FCFF - Intereses(1 - t) + \text{Endeudamiento neto}$$
"""

# %%
def flujo_libre(ebitda, da, tasa, capex, delta_ctn, intereses=0.0, endeudamiento_neto=0.0):
    ebit = ebitda - da
    nopat = ebit * (1 - tasa)
    fcff = nopat + da - capex - delta_ctn
    fcfe = fcff - intereses * (1 - tasa) + endeudamiento_neto
    return pd.Series({'EBITDA': ebitda, 'EBIT': ebit, 'NOPAT': nopat, '(+) D&A': da,
                      '(−) CapEx': -capex, '(−) Δ capital de trabajo': -delta_ctn,
                      'FCFF': fcff, 'FCFE': fcfe})

flujo_libre(ebitda=1_000, da=200, tasa=0.30, capex=350, delta_ctn=80, intereses=90, endeudamiento_neto=50)

# %% [markdown]
"""
## 4. Cuando el EBITDA engaña

Dos empresas con el mismo EBITDA. Una necesita reinvertir casi todo en equipo y capital de
trabajo; la otra no. El "múltiplo de EBITDA" las trataría igual.
"""

# %%
comparacion = pd.DataFrame({
    'Software': flujo_libre(ebitda=500, da=30, tasa=0.30, capex=40, delta_ctn=10),
    'Aerolínea': flujo_libre(ebitda=500, da=280, tasa=0.30, capex=380, delta_ctn=60),
})
fig, ax = plt.subplots()
comparacion.loc[['EBITDA', 'NOPAT', 'FCFF']].T.plot.bar(ax=ax, rot=0)
ax.set_title('Mismo EBITDA, flujos libres muy distintos')
limpiar(ax, None, '$')
plt.show()
comparacion.round(1)

# %% [markdown]
"""
## Ejercicios

LogisticsPro (sesión 4): ventas 5,000,000; utilidad neta 300,000; activos 2,500,000;
patrimonio 1,000,000; EBITDA 600,000; depreciación 100,000; EBIT 500,000; impuestos 25 %; CapEx
150,000; aumento de capital de trabajo 50,000; intereses 50,000.

**Ejercicio 1.** Calcula los tres factores DuPont: `[margen neto, rotación, multiplicador]`.
"""

# %%
factores = None  # ← tu cálculo aquí

# %%
comprobar('s22.1', factores)

# %% [solucion]
d = dupont3(ventas=5_000_000, un=300_000, activos=2_500_000, patrimonio=1_000_000)
factores = [d['Margen neto'], d['Rotación'], d['Multiplicador']]

# %% [markdown]
"""
**Ejercicio 2.** Calcula el NOPAT.
"""

# %%
nopat = None  # ← tu cálculo aquí

# %%
comprobar('s22.2', nopat)

# %% [solucion]
nopat = 500_000 * (1 - 0.25)

# %% [markdown]
"""
**Ejercicio 3.** Calcula el FCFF.
"""

# %%
fcff = None  # ← tu cálculo aquí

# %%
comprobar('s22.3', fcff)

# %% [solucion]
fcff = flujo_libre(ebitda=600_000, da=100_000, tasa=0.25, capex=150_000, delta_ctn=50_000)['FCFF']

# %% [markdown]
"""
**Ejercicio 4.** Si la empresa no pidió ni pagó deuda en el año, ¿cuál es su FCFE?
"""

# %%
fcfe = None  # ← tu cálculo aquí

# %%
comprobar('s22.4', fcfe)

# %% [solucion]
fcfe = fcff - 50_000 * (1 - 0.25)
