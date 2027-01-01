# %% [markdown]
"""
# Semana 40 · Proyecto final: reporte de inversión integral

Este notebook es un **esqueleto del proyecto final**: lleva una empresa ficticia, *AndesRetail*,
por todo el proceso del curso, desde los estados históricos hasta la recomendación. Para tu
proyecto, reemplaza los datos de la sección 1 con los de la empresa que elegiste y vuelve a
ejecutar todo.

1. Datos históricos y ratios (semanas 7–9, 21–23).
2. Proyección de estados financieros (semana 18).
3. WACC (semana 24) y DCF (semana 37).
4. Comparables (semana 38).
5. Riesgo: sensibilidad y Monte Carlo sobre la valuación (semanas 20 y 32).
6. Precio objetivo y recomendación.
"""

# %% [markdown]
"""
## 1. Datos históricos
"""

# %%
historico = pd.DataFrame({
    'ventas': [8_200, 8_900, 9_800, 10_500],
    'costo de ventas': [5_740, 6_180, 6_760, 7_200],
    'gastos operativos': [1_480, 1_570, 1_700, 1_800],
    'D&A': [310, 330, 360, 390],
    'intereses': [150, 160, 170, 175],
    'CapEx': [420, 460, 520, 540],
    'capital de trabajo': [900, 960, 1_060, 1_120],
    'deuda neta': [2_300, 2_400, 2_450, 2_500],
    'patrimonio': [3_800, 4_150, 4_560, 5_020],
}, index=[2021, 2022, 2023, 2024])
t = 0.30
historico['EBITDA'] = historico['ventas'] - historico['costo de ventas'] - historico['gastos operativos']
historico['EBIT'] = historico['EBITDA'] - historico['D&A']
historico['utilidad neta'] = (historico['EBIT'] - historico['intereses']) * (1 - t)

ratios = pd.DataFrame({
    'crecimiento ventas': historico['ventas'].pct_change(),
    'margen EBITDA': historico['EBITDA'] / historico['ventas'],
    'margen neto': historico['utilidad neta'] / historico['ventas'],
    'ROE': historico['utilidad neta'] / historico['patrimonio'],
    'deuda neta / EBITDA': historico['deuda neta'] / historico['EBITDA'],
    'cobertura intereses': historico['EBIT'] / historico['intereses'],
})
ratios.style.format('{:.2f}').format({c: '{:.1%}' for c in ['crecimiento ventas', 'margen EBITDA', 'margen neto', 'ROE']})

# %% [markdown]
"""
## 2. Proyección a 5 años

Los supuestos se anclan en el histórico: crecimiento que converge a 4 %, margen EBITDA estable,
CapEx y D&A como % de ventas (el CapEx algo por encima de la D&A para sostener el
crecimiento) y capital de trabajo como % de ventas.
"""

# %%
ult = historico.iloc[-1]
sup = pd.DataFrame({
    'crecimiento': [0.065, 0.06, 0.055, 0.05, 0.04],
    'margen EBITDA': [ratios['margen EBITDA'].iloc[-1]] * 5,
    'D&A % ventas': [ult['D&A'] / ult['ventas']] * 5,
    'CapEx % ventas': [0.04] * 5,
    'CTN % ventas': [ult['capital de trabajo'] / ult['ventas']] * 5,
}, index=range(2025, 2030))

proy = pd.DataFrame(index=sup.index)
proy['ventas'] = ult['ventas'] * (1 + sup['crecimiento']).cumprod()
proy['EBITDA'] = proy['ventas'] * sup['margen EBITDA']
proy['D&A'] = proy['ventas'] * sup['D&A % ventas']
proy['EBIT'] = proy['EBITDA'] - proy['D&A']
proy['NOPAT'] = proy['EBIT'] * (1 - t)
proy['CapEx'] = proy['ventas'] * sup['CapEx % ventas']
ctn = proy['ventas'] * sup['CTN % ventas']
proy['Δ CTN'] = ctn.diff().fillna(ctn.iloc[0] - ult['capital de trabajo'])
proy['FCFF'] = proy['NOPAT'] + proy['D&A'] - proy['CapEx'] - proy['Δ CTN']
proy.round(1)

# %% [markdown]
"""
## 3. WACC y DCF
"""

# %%
mercado = {'precio': 38.0, 'acciones': 220, 'rf': 0.075, 'prima': 0.055, 'beta': 0.90,
           'rd': 0.09, 'g': 0.04}
e = mercado['precio'] * mercado['acciones']
d = ult['deuda neta']
re = mercado['rf'] + mercado['beta'] * mercado['prima']
wacc = e / (e + d) * re + d / (e + d) * mercado['rd'] * (1 - t)

def valor_dcf(fcff, wacc, g, deuda_neta, acciones):
    tt = np.arange(1, len(fcff) + 1)
    vp = (fcff / (1 + wacc) ** tt).sum()
    vt = fcff[-1] * (1 + g) / (wacc - g) / (1 + wacc) ** len(fcff)
    return (vp + vt - deuda_neta) / acciones

precio_dcf = valor_dcf(proy['FCFF'].to_numpy(), wacc, mercado['g'], d, mercado['acciones'])
print(f'Costo del patrimonio {re:.2%} | WACC {wacc:.2%}')
print(f'Valor por acción (DCF): {precio_dcf:.2f}  frente a precio de mercado {mercado["precio"]:.2f}')

# %% [markdown]
"""
## 4. Comparables
"""

# %%
comps = pd.DataFrame({'EV/EBITDA': [7.8, 8.6, 6.9, 9.4, 8.1], 'P/E': [14.5, 16.0, 12.2, 18.8, 15.1]},
                     index=['Retail A', 'Retail B', 'Retail C', 'Retail D', 'Retail E'])
ebitda_fwd = proy['EBITDA'].iloc[0]
un_fwd = (proy['EBIT'].iloc[0] - ult['intereses']) * (1 - t)
precio_ev = (comps['EV/EBITDA'].median() * ebitda_fwd - d) / mercado['acciones']
precio_pe = comps['P/E'].median() * un_fwd / mercado['acciones']
precio_comps = (precio_ev + precio_pe) / 2
print(f'Por EV/EBITDA: {precio_ev:.2f}  | por P/E: {precio_pe:.2f}  | promedio: {precio_comps:.2f}')

# %% [markdown]
"""
## 5. Riesgo: ¿qué tan seguro es el precio objetivo?

Simulamos la incertidumbre de los tres supuestos que más pesan: crecimiento, margen y WACC.
"""

# %%
rng = np.random.default_rng(40)
N = 20_000
shock_crec = rng.normal(0, 0.015, N)
shock_margen = rng.normal(0, 0.012, N)
wacc_sim = rng.normal(wacc, 0.008, N)

precios = np.empty(N)
for i in range(N):
    ventas = ult['ventas'] * np.cumprod(1 + sup['crecimiento'].to_numpy() + shock_crec[i])
    ebitda = ventas * (sup['margen EBITDA'].to_numpy() + shock_margen[i])
    da = ventas * sup['D&A % ventas'].to_numpy()
    ctn_i = ventas * sup['CTN % ventas'].to_numpy()
    dctn = np.diff(np.concatenate([[ult['capital de trabajo']], ctn_i]))
    fcff = (ebitda - da) * (1 - t) + da - ventas * sup['CapEx % ventas'].to_numpy() - dctn
    precios[i] = valor_dcf(fcff, wacc_sim[i], mercado['g'], d, mercado['acciones'])

p_arriba = (precios > mercado['precio']).mean()
fig, ax = plt.subplots()
ax.hist(precios, bins=70, color='#1f77b4', alpha=0.75)
ax.axvline(mercado['precio'], color='#d62728', linestyle='--', label='Precio de mercado')
ax.axvline(precio_dcf, color='black', linestyle=':', label='DCF caso base')
ax.set_title(f'Valor por acción simulado — P(valor > precio) = {p_arriba:.0%}')
limpiar(ax, 'Valor por acción', 'Frecuencia')
plt.show()
print(f'Percentiles 10–50–90: {np.percentile(precios, [10, 50, 90]).round(2)}')

# %% [markdown]
"""
## 6. Precio objetivo y recomendación

Se pondera el DCF (60 %) y los comparables (40 %). La recomendación sigue una regla explícita:

| Potencial | Recomendación |
|---|---|
| > +15 % | Comprar |
| entre −10 % y +15 % | Mantener |
| < −10 % | Vender |
"""

# %%
def recomendacion(potencial):
    return 'comprar' if potencial > 0.15 else 'vender' if potencial < -0.10 else 'mantener'

objetivo = 0.6 * precio_dcf + 0.4 * precio_comps
potencial = objetivo / mercado['precio'] - 1
print(f'Precio objetivo: {objetivo:.2f}  | potencial {potencial:+.1%}  -> {recomendacion(potencial).upper()}')

# %% [markdown]
"""
## Ejercicios

Una empresa cotiza en $50. Tu DCF da $61 por acción y los comparables, $55.

**Ejercicio 1.** Con la ponderación 60 % DCF / 40 % comparables, ¿cuál es el precio objetivo?
"""

# %%
objetivo_ej = None  # ← tu cálculo aquí

# %%
comprobar('s40.1', objetivo_ej)

# %% [solucion]
objetivo_ej = 0.6 * 61 + 0.4 * 55

# %% [markdown]
"""
**Ejercicio 2.** ¿Cuál es el potencial de alza (como proporción)?
"""

# %%
potencial_ej = None  # ← tu cálculo aquí

# %%
comprobar('s40.2', potencial_ej)

# %% [solucion]
potencial_ej = objetivo_ej / 50 - 1

# %% [markdown]
"""
**Ejercicio 3.** Según la regla de la sección 6, ¿qué recomiendas? Responde `'comprar'`,
`'mantener'` o `'vender'`.
"""

# %%
recomendacion_ej = None  # ← tu cálculo aquí

# %%
comprobar('s40.3', recomendacion_ej)

# %% [solucion]
recomendacion_ej = recomendacion(potencial_ej)

# %% [markdown]
"""
**Ejercicio 4.** Para *AndesRetail*, ¿cuál es el WACC calculado en la sección 3?
"""

# %%
wacc_andes = None  # ← tu cálculo aquí

# %%
comprobar('s40.4', wacc_andes)

# %% [solucion]
wacc_andes = wacc
