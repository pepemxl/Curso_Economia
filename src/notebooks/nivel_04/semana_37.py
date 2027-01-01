# %% [markdown]
"""
# Semana 37 · Valuación por flujos descontados (DCF) y valor terminal

Temas: proyectar el FCFF desde supuestos, descontar al WACC, valor terminal por crecimiento
perpetuo y por múltiplo de salida, del *enterprise value* al precio por acción, y la
sensibilidad del resultado a WACC y $g$.
"""

# %% [markdown]
"""
## 1. Proyectar el FCFF desde supuestos

CloudCorp: ventas de 1,000 que crecen a tasas decrecientes, margen EBIT que mejora y
reinversión ligada a las ventas.
"""

# %%
anios = np.arange(1, 6)
supuestos = pd.DataFrame({
    'crecimiento': [0.20, 0.17, 0.14, 0.10, 0.07],
    'margen EBIT': [0.15, 0.17, 0.19, 0.20, 0.20],
    'CapEx % ventas': [0.08, 0.07, 0.06, 0.05, 0.05],
    'D&A % ventas': [0.05, 0.05, 0.05, 0.045, 0.045],
    'CTN % Δventas': [0.10] * 5,
}, index=pd.Index(anios, name='año'))

def proyectar(s, ventas0=1_000, t=0.25):
    p = pd.DataFrame(index=s.index)
    p['ventas'] = ventas0 * (1 + s['crecimiento']).cumprod()
    p['EBIT'] = p['ventas'] * s['margen EBIT']
    p['NOPAT'] = p['EBIT'] * (1 - t)
    p['D&A'] = p['ventas'] * s['D&A % ventas']
    p['CapEx'] = p['ventas'] * s['CapEx % ventas']
    p['Δ CTN'] = p['ventas'].diff().fillna(p['ventas'].iloc[0] - ventas0) * s['CTN % Δventas']
    p['FCFF'] = p['NOPAT'] + p['D&A'] - p['CapEx'] - p['Δ CTN']
    return p

proy = proyectar(supuestos)
proy.round(1)

# %% [markdown]
"""
## 2. Descontar y sumar el valor terminal

$$EV = \sum_{t=1}^{N}\frac{FCFF_t}{(1+WACC)^t} + \frac{VT_N}{(1+WACC)^N}
\qquad VT_N^{Gordon} = \frac{FCFF_N(1+g)}{WACC - g}$$
"""

# %%
def dcf(fcff, wacc, g=None, multiplo=None, ebitda_final=None, deuda_neta=0.0, acciones=1.0):
    fcff = np.asarray(fcff, dtype=float)
    t = np.arange(1, len(fcff) + 1)
    vp_flujos = (fcff / (1 + wacc) ** t).sum()
    if g is not None:
        vt = fcff[-1] * (1 + g) / (wacc - g)
    else:
        vt = multiplo * ebitda_final
    vp_vt = vt / (1 + wacc) ** len(fcff)
    ev = vp_flujos + vp_vt
    equity = ev - deuda_neta
    return pd.Series({'VP flujos': vp_flujos, 'Valor terminal': vt, 'VP valor terminal': vp_vt,
                      'Enterprise value': ev, '% del EV en el VT': vp_vt / ev,
                      'Equity value': equity, 'Precio por acción': equity / acciones})

ebitda_5 = proy['EBIT'].iloc[-1] + proy['D&A'].iloc[-1]
resultado = pd.DataFrame({
    'Gordon (g = 3 %)': dcf(proy['FCFF'], 0.10, g=0.03, deuda_neta=300, acciones=50),
    'Múltiplo de salida (10x EBITDA)': dcf(proy['FCFF'], 0.10, multiplo=10, ebitda_final=ebitda_5,
                                           deuda_neta=300, acciones=50),
})
resultado.round(3)

# %% [markdown]
"""
El valor terminal suele ser **más de la mitad** del EV: por eso los supuestos de largo plazo
($g$ y WACC) dominan el resultado. Conviene comprobar qué múltiplo implica el $g$ elegido (y
viceversa).
"""

# %%
vt_gordon = resultado.loc['Valor terminal', 'Gordon (g = 3 %)']
print(f'El VT por Gordon implica un múltiplo de {vt_gordon / ebitda_5:.1f}x EBITDA')

# %% [markdown]
"""
## 3. Sensibilidad: WACC × crecimiento perpetuo
"""

# %%
waccs = [0.08, 0.09, 0.10, 0.11, 0.12]
gs = [0.015, 0.02, 0.025, 0.03, 0.035]
sens = pd.DataFrame([[dcf(proy['FCFF'], w, g=g, deuda_neta=300, acciones=50)['Precio por acción'] for g in gs]
                     for w in waccs], index=pd.Index(waccs, name='WACC'), columns=pd.Index(gs, name='g'))
sens.style.format('{:.2f}').background_gradient(cmap='RdYlGn', axis=None)

# %% [markdown]
"""
## 4. El error más común: g cerca del WACC

Cuando $g \to WACC$, el valor terminal explota. Un $g$ perpetuo no debería superar el
crecimiento nominal de largo plazo de la economía.
"""

# %%
gs_fino = np.linspace(0.0, 0.095, 100)
fig, ax = plt.subplots()
ax.plot(gs_fino * 100, [dcf(proy['FCFF'], 0.10, g=g, deuda_neta=300, acciones=50)['Precio por acción'] for g in gs_fino])
ax.axvline(10, color='#d62728', linestyle=':', label='WACC = 10 %')
ax.set_title('Precio por acción según el crecimiento perpetuo')
limpiar(ax, 'g (%)', 'Precio por acción')
plt.show()

# %% [markdown]
"""
## Ejercicios

LogiTrans (sesión 4): WACC 12 %; FCFF de 50, 60 y 70 millones en los años 1 a 3; $g = 1.5\%$;
deuda neta 40 millones; 5 millones de acciones.

**Ejercicio 1.** Valor presente de los tres flujos explícitos.
"""

# %%
vp_explicito = None  # ← tu cálculo aquí

# %%
comprobar('s37.1', vp_explicito)

# %% [solucion]
r = dcf([50, 60, 70], 0.12, g=0.015, deuda_neta=40, acciones=5)
vp_explicito = r['VP flujos']

# %% [markdown]
"""
**Ejercicio 2.** Valor presente del valor terminal.
"""

# %%
vp_terminal = None  # ← tu cálculo aquí

# %%
comprobar('s37.2', vp_terminal)

# %% [solucion]
vp_terminal = 70 * 1.015 / (0.12 - 0.015) / 1.12 ** 3

# %% [markdown]
"""
**Ejercicio 3.** Enterprise value.
"""

# %%
ev_logitrans = None  # ← tu cálculo aquí

# %%
comprobar('s37.3', ev_logitrans)

# %% [solucion]
ev_logitrans = vp_explicito + vp_terminal

# %% [markdown]
"""
**Ejercicio 4.** Valor intrínseco por acción.
"""

# %%
precio_objetivo = None  # ← tu cálculo aquí

# %%
comprobar('s37.4', precio_objetivo)

# %% [solucion]
precio_objetivo = (ev_logitrans - 40) / 5
