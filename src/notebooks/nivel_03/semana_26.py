# %% [markdown]
"""
# Semana 26 · Estructura de capital (Modigliani-Miller) y política de dividendos

Temas: M&M sin y con impuestos, el escudo fiscal, el costo del patrimonio según el
apalancamiento (proposición II), la teoría del *trade-off* con costos de quiebra y la
equivalencia entre dividendos y recompras.
"""

# %% [markdown]
"""
## 1. Modigliani-Miller

* **Sin impuestos:** el valor de la empresa no depende de cómo se financia: $V_L = V_U$.
* **Con impuestos:** los intereses son deducibles, así que la deuda crea un **escudo fiscal**:
  $V_L = V_U + T_c D$ (si la deuda es permanente).

Proposición II: el costo del patrimonio sube con el apalancamiento,

$$r_E = r_U + (r_U - r_D)(1 - T_c)\frac{D}{E}$$
"""

# %%
def mm(vu, deuda, tc, ru, rd):
    vl = vu + tc * deuda
    e = vl - deuda
    re = ru + (ru - rd) * (1 - tc) * deuda / e
    wacc = e / vl * re + deuda / vl * rd * (1 - tc)
    return pd.Series({'V_L': vl, 'E': e, 'r_E': re, 'WACC': wacc})

deudas = np.linspace(0, 6_000, 61)
tabla = pd.DataFrame([mm(10_000, d, 0.25, 0.10, 0.06) for d in deudas], index=deudas)

fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
axes[0].plot(deudas, tabla['V_L'], label='Con impuestos')
axes[0].axhline(10_000, color='gray', linestyle=':', label='Sin impuestos')
axes[0].set_title('Valor de la empresa')
limpiar(axes[0], 'Deuda', 'Valor')
axes[1].plot(deudas, tabla['r_E'] * 100, label='Costo del patrimonio')
axes[1].plot(deudas, tabla['WACC'] * 100, label='WACC')
axes[1].set_title('Costos de capital (M&M con impuestos)')
limpiar(axes[1], 'Deuda', '%')
plt.show()

# %% [markdown]
"""
Según M&M con impuestos, la empresa debería financiarse **sólo** con deuda. En la realidad no
lo hace porque la deuda también trae **costos de dificultades financieras**.

## 2. La teoría del *trade-off*

$$V_L = V_U + VP(\text{escudo fiscal}) - VP(\text{costos de quiebra esperados})$$

Modelamos una probabilidad de quiebra que crece con la deuda y un costo de quiebra de 30 % del
valor sin deuda.
"""

# %%
def valor_tradeoff(deuda, vu=10_000, tc=0.25, costo_quiebra=0.30):
    prob_quiebra = 1 / (1 + np.exp(-(deuda / vu - 0.55) * 12))     # logística
    return vu + tc * deuda - prob_quiebra * costo_quiebra * vu

valores = valor_tradeoff(deudas)
optima = deudas[valores.argmax()]
fig, ax = plt.subplots()
ax.plot(deudas, 10_000 + 0.25 * deudas, '--', label='Sólo escudo fiscal (M&M)')
ax.plot(deudas, valores, linewidth=3, label='Con costos de quiebra')
ax.axvline(optima, color='gray', linestyle=':', label=f'Deuda óptima ≈ {optima:,.0f}')
ax.set_title('Estructura de capital óptima (trade-off)')
limpiar(ax, 'Deuda', 'Valor de la empresa')
plt.show()

# %% [markdown]
"""
## 3. El apalancamiento en el EPS: la gráfica EBIT–EPS

Con poco EBIT, la deuda **reduce** las utilidades por acción; con mucho EBIT, las **aumenta**.
El punto de indiferencia es el EBIT donde ambas estructuras dan el mismo EPS.
"""

# %%
ebit = np.linspace(0, 3_000, 100)
estructuras = {
    'Sin deuda (200 acciones)': dict(deuda=0, acciones=200),
    'Con deuda 5,000 al 8 % (100 acciones)': dict(deuda=5_000, acciones=100),
}
fig, ax = plt.subplots()
for nombre, e in estructuras.items():
    eps = (ebit - e['deuda'] * 0.08) * (1 - 0.25) / e['acciones']
    ax.plot(ebit, eps, label=nombre)
indiferencia = 0.08 * 5_000 * 200 / (200 - 100)       # EBIT donde los EPS se igualan
ax.axvline(indiferencia, color='gray', linestyle=':', label=f'Indiferencia: EBIT = {indiferencia:,.0f}')
ax.axhline(0, color='black', linewidth=0.8)
ax.set_title('EBIT frente a EPS')
limpiar(ax, 'EBIT', 'EPS')
plt.show()

# %% [markdown]
"""
## 4. Dividendos frente a recompra de acciones

Sin impuestos ni costos, ambas devuelven el mismo valor al accionista. La diferencia está en
cómo se reparte: el dividendo baja el precio; la recompra baja el número de acciones.
"""

# %%
efectivo_a_devolver, acciones, valor_empresa = 1_000, 100, 11_000
precio = valor_empresa / acciones

dividendo = pd.Series({
    'Precio después': (valor_empresa - efectivo_a_devolver) / acciones,
    'Efectivo recibido por acción': efectivo_a_devolver / acciones,
    'Acciones en circulación': acciones,
})
recompradas = efectivo_a_devolver / precio
recompra = pd.Series({
    'Precio después': (valor_empresa - efectivo_a_devolver) / (acciones - recompradas),
    'Efectivo recibido por acción': 0.0,
    'Acciones en circulación': acciones - recompradas,
})
resultado = pd.DataFrame({'Dividendo': dividendo, 'Recompra': recompra})
resultado.loc['Riqueza por acción original'] = resultado.loc['Precio después'] + resultado.loc['Efectivo recibido por acción']
resultado.round(2)

# %% [markdown]
"""
## Ejercicios

BlueSky (sesión 4): sin deuda vale 10,000 millones; impuesto corporativo 25 %; emite 3,000
millones en bonos al 8 % para recomprar acciones.

**Ejercicio 1.** Calcula el valor de la empresa apalancada $V_L$.
"""

# %%
vl_bluesky = None  # ← tu cálculo aquí

# %%
comprobar('s26.1', vl_bluesky)

# %% [solucion]
vl_bluesky = 10_000 + 3_000 * 0.25

# %% [markdown]
"""
**Ejercicio 2.** ¿Cuánto ahorra al año en impuestos gracias a la deuda?
"""

# %%
escudo_anual = None  # ← tu cálculo aquí

# %%
comprobar('s26.2', escudo_anual)

# %% [solucion]
escudo_anual = 3_000 * 0.08 * 0.25

# %% [markdown]
"""
**Ejercicio 3.** ¿Cuánto vale ahora el patrimonio de BlueSky?
"""

# %%
e_bluesky = None  # ← tu cálculo aquí

# %%
comprobar('s26.3', e_bluesky)

# %% [solucion]
e_bluesky = vl_bluesky - 3_000

# %% [markdown]
"""
**Ejercicio 4.** Si el costo de capital sin deuda es $r_U = 10\%$, ¿cuál es el nuevo costo del
patrimonio según la proposición II con impuestos?
"""

# %%
re_bluesky = None  # ← tu cálculo aquí

# %%
comprobar('s26.4', re_bluesky)

# %% [solucion]
re_bluesky = mm(10_000, 3_000, 0.25, 0.10, 0.08)['r_E']
