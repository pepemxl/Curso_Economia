# %% [markdown]
"""
# Semana 33 · Banca comercial, banca de inversión y el multiplicador bancario

Temas: el balance de un banco y su margen financiero, la creación de dinero con reserva
fraccional, el multiplicador con fugas (efectivo y reservas excedentes) y las comisiones de la
banca de inversión.
"""

# %% [markdown]
"""
## 1. Cómo gana dinero un banco comercial

Capta depósitos baratos y presta más caro. El **margen financiero neto** (NIM) es la
diferencia, relativa a los activos que generan intereses.
"""

# %%
activos = pd.DataFrame({
    'saldo': [8_000, 25_000, 50_000, 12_000],
    'tasa': [0.00, 0.075, 0.12, 0.09],
}, index=['Efectivo y reservas', 'Bonos del gobierno', 'Cartera de créditos', 'Hipotecas'])
pasivos = pd.DataFrame({
    'saldo': [40_000, 35_000, 9_000],
    'tasa': [0.005, 0.065, 0.085],
}, index=['Depósitos a la vista', 'Depósitos a plazo', 'Deuda emitida'])

ingresos = (activos['saldo'] * activos['tasa']).sum()
costos = (pasivos['saldo'] * pasivos['tasa']).sum()
productivos = activos['saldo'][activos['tasa'] > 0].sum()
capital = activos['saldo'].sum() - pasivos['saldo'].sum()
print(f'Ingresos por intereses: {ingresos:,.0f}   Costos: {costos:,.0f}   Margen: {ingresos - costos:,.0f}')
print(f'NIM: {(ingresos - costos) / productivos:.2%}   Capital: {capital:,} ({capital / activos["saldo"].sum():.1%} de los activos)')

# %% [markdown]
"""
## 2. La creación de dinero, ronda por ronda

Con un coeficiente de reserva $r$, cada depósito se presta en $(1 - r)$, ese préstamo se
deposita en otro banco, y así sucesivamente. El total converge a:

$$\Delta M = \frac{\Delta \text{Base}}{r}$$
"""

# %%
def rondas(inyeccion, reserva, n=30):
    depositos = inyeccion * (1 - reserva) ** np.arange(n)
    return pd.DataFrame({'depósito': depositos, 'reserva': depositos * reserva,
                         'préstamo': depositos * (1 - reserva)}, index=pd.RangeIndex(1, n + 1, name='ronda'))

r = rondas(500, 0.20)
display(r.head(6).round(2))
print(f'Dinero creado tras 30 rondas: {r["depósito"].sum():,.1f}  (límite {500 / 0.20:,.0f})')

fig, ax = plt.subplots()
for reserva in [0.10, 0.20, 0.25]:
    ax.plot(rondas(500, reserva)['depósito'].cumsum(), label=f'Reserva {reserva:.0%}')
ax.set_title('Dinero acumulado a partir de 500 de base monetaria')
limpiar(ax, 'Ronda', 'Dinero creado')
plt.show()

# %% [markdown]
"""
## 3. Las fugas que reducen el multiplicador

Si el público guarda una fracción $c$ de su dinero en **efectivo** (fuera del banco) y los
bancos guardan **reservas excedentes** $e$:

$$m = \frac{1 + c}{r + e + c}$$
"""

# %%
def multiplicador(r, c=0.0, e=0.0):
    return (1 + c) / (r + e + c)

casos = pd.DataFrame([
    ('Libro de texto', 0.10, 0.00, 0.00),
    ('Con efectivo en manos del público', 0.10, 0.15, 0.00),
    ('Crisis: bancos acumulan reservas', 0.10, 0.15, 0.20),
], columns=['caso', 'r', 'c', 'e']).set_index('caso')
casos['m'] = multiplicador(casos['r'], casos['c'], casos['e'])
casos['dinero por 100 de base'] = casos['m'] * 100
casos.round(2)

# %% [markdown]
"""
Por eso en 2008–2009 la Fed multiplicó la base monetaria sin que la masa monetaria creciera en
la misma proporción: los bancos se quedaron con el dinero como reservas excedentes.

## 4. Banca de inversión: comisiones de una colocación

En una oferta pública el banco cobra un **spread de colocación** y, si garantiza la venta
(*firm commitment*), asume el riesgo de no colocar todo.
"""

# %%
acciones, precio = 20_000_000, 25.0
spread = 0.045
monto = acciones * precio
print(f'Monto colocado: {dinero(monto, 0)}')
print(f'Comisión del sindicato ({spread:.1%}): {dinero(monto * spread, 0)}')
print(f'Recibe la empresa: {dinero(monto * (1 - spread), 0)}')

# Si el banco garantiza y sólo coloca 85 % al precio, vende el resto con 12 % de descuento
colocado = 0.85
ingreso_banco = acciones * colocado * precio + acciones * (1 - colocado) * precio * 0.88
pago_empresa = monto * (1 - spread)
print(f'Resultado del banco con colocación parcial: {dinero(ingreso_banco - pago_empresa, 0)}')

# %% [markdown]
"""
## Ejercicios

Atlantic Republic (sesión 4): coeficiente de reserva de 20 % y el banco central inyecta 500
millones.

**Ejercicio 1.** ¿Cuál es el multiplicador bancario?
"""

# %%
m_atlantic = None  # ← tu cálculo aquí

# %%
comprobar('s33.1', m_atlantic)

# %% [solucion]
m_atlantic = multiplicador(0.20)

# %% [markdown]
"""
**Ejercicio 2.** ¿Cuánto dinero puede crear el sistema como máximo (en millones)?
"""

# %%
dinero_max = None  # ← tu cálculo aquí

# %%
comprobar('s33.2', dinero_max)

# %% [solucion]
dinero_max = 500 * m_atlantic

# %% [markdown]
"""
**Ejercicio 3.** Si los bancos guardan 5 % adicional de reservas excedentes:
`[nuevo multiplicador, dinero creado]`.
"""

# %%
crisis = None  # ← tu cálculo aquí

# %%
comprobar('s33.3', crisis)

# %% [solucion]
m_crisis = multiplicador(0.20, e=0.05)
crisis = [m_crisis, 500 * m_crisis]

# %% [markdown]
"""
**Ejercicio 4.** Con reserva de 20 % y si el público guarda además 10 % en efectivo, ¿cuál es
el multiplicador?
"""

# %%
m_efectivo = None  # ← tu cálculo aquí

# %%
comprobar('s33.4', m_efectivo)

# %% [solucion]
m_efectivo = multiplicador(0.20, c=0.10)
