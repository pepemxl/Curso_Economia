# %% [markdown]
"""
# Semana 36 · Planeación tributaria, impuestos diferidos y fiscalidad internacional

Temas: diferencias temporarias entre depreciación contable y fiscal, pasivo por impuesto
diferido (DTL) y su reversión, pérdidas fiscales (NOL) y su valor, conciliación de la tasa
efectiva y precios de transferencia.
"""

# %% [markdown]
"""
## 1. Depreciación contable frente a fiscal: el DTL

Para los estados financieros la empresa deprecia en línea recta; para el fisco, de forma
acelerada. Al principio paga **menos** impuesto del que reporta: la diferencia es un **pasivo
por impuesto diferido** que se revierte en los últimos años.
"""

# %%
costo, vida, t = 1_000, 5, 0.30
contable = np.full(vida, costo / vida)
fiscal = np.array([400, 240, 144, 108, 108], dtype=float)        # saldo doble decreciente, ajustado
assert np.isclose(fiscal.sum(), costo)

ebitda = 600
tabla = pd.DataFrame({
    'dep. contable': contable,
    'dep. fiscal': fiscal,
    'impuesto contable': (ebitda - contable) * t,
    'impuesto en caja': (ebitda - fiscal) * t,
}, index=pd.RangeIndex(1, vida + 1, name='año'))
tabla['diferencia temporaria acumulada'] = (fiscal - contable).cumsum()
tabla['saldo DTL'] = tabla['diferencia temporaria acumulada'] * t
tabla['variación DTL'] = tabla['saldo DTL'].diff().fillna(tabla['saldo DTL'])
tabla.round(1)

# %%
fig, ax = plt.subplots()
ax.bar(tabla.index, tabla['saldo DTL'], color='#9467bd', label='Saldo DTL')
ax.plot(tabla.index, tabla['impuesto contable'] - tabla['impuesto en caja'], marker='o', color='#ff7f0e',
        label='Impuesto diferido del año')
ax.axhline(0, color='black', linewidth=0.8)
ax.set_title('El DTL se crea y luego se revierte')
limpiar(ax, 'Año', '$')
plt.show()
print('Impuesto total igual en ambos casos:', tabla['impuesto contable'].sum(), '=', tabla['impuesto en caja'].sum())

# %% [markdown]
"""
El impuesto total es el mismo, pero pagarlo **después** vale dinero: el valor presente del
ahorro es el beneficio real de la depreciación acelerada.
"""

# %%
factores = 1 / 1.10 ** tabla.index.to_numpy()
ahorro = ((tabla['impuesto contable'] - tabla['impuesto en caja']) * factores).sum()
print(f'Valor presente del diferimiento (al 10 %): {dinero(ahorro)}')

# %% [markdown]
"""
## 2. Pérdidas fiscales (NOL): un activo con fecha de caducidad

Una empresa con pérdidas acumuladas no paga impuestos sobre sus utilidades futuras hasta
agotarlas. Su valor depende de **cuándo** se pueden usar.
"""

# %%
def usar_nol(utilidades, nol, t, limite_anual=None, anios_vigencia=None):
    filas, saldo = [], nol
    for anio, u in enumerate(utilidades, 1):
        if anios_vigencia and anio > anios_vigencia:
            saldo = 0.0
        disponible = saldo if limite_anual is None else min(saldo, limite_anual * u)
        uso = min(max(u, 0), disponible)
        saldo -= uso
        filas.append({'año': anio, 'utilidad': u, 'NOL usado': uso, 'impuesto': (u - uso) * t,
                      'ahorro': uso * t, 'NOL restante': saldo})
    return pd.DataFrame(filas).set_index('año')

utilidades = [50, 80, 120, 150, 180, 200, 220]
nol = usar_nol(utilidades, nol=500, t=0.30, anios_vigencia=5)
vp_nol = (nol['ahorro'] / 1.10 ** nol.index.to_numpy()).sum()
print(f'NOL de 500: valor nominal del ahorro {nol["ahorro"].sum():.0f}, valor presente {vp_nol:.1f}')
nol

# %% [markdown]
"""
## 3. Conciliación de la tasa efectiva

Las empresas explican por qué su tasa efectiva difiere de la estatutaria. Cada partida se
expresa en puntos porcentuales sobre la utilidad antes de impuestos.
"""

# %%
uai = 1_000
partidas = pd.Series({
    'Impuesto a la tasa estatutaria (30 %)': uai * 0.30,
    'Gastos no deducibles': 25,
    'Ingresos exentos': -18,
    'Filiales con tasa menor': -60,
    'Uso de pérdidas fiscales no reconocidas': -22,
})
conciliacion = pd.DataFrame({'monto': partidas, 'puntos de tasa': partidas / uai})
conciliacion.loc['Impuesto total / tasa efectiva'] = conciliacion.sum()
conciliacion.style.format({'monto': '{:,.0f}', 'puntos de tasa': '{:.1%}'})

# %% [markdown]
"""
## 4. Precios de transferencia

Mover utilidad entre filiales cambia el impuesto consolidado. El principio de **plena
competencia** (*arm's length*) exige que el precio entre filiales sea el que pactarían partes
independientes; por eso esta planeación tiene límites legales (BEPS, impuesto mínimo global de
15 %).
"""

# %%
def consolidado(utilidades, tasas, regalias=0.0, de='EE. UU.', a='Bermudas', minimo_global=None):
    u = dict(utilidades)
    u[de] -= regalias
    u[a] += regalias
    imp = {pais: u[pais] * tasas[pais] for pais in u}
    if minimo_global:
        imp = {pais: max(imp[pais], u[pais] * minimo_global) for pais in u}
    return pd.DataFrame({'utilidad': u, 'tasa': tasas, 'impuesto': imp})

utilidades = {'EE. UU.': 100, 'Bermudas': 80}
tasas = {'EE. UU.': 0.21, 'Bermudas': 0.0}
for nombre, kwargs in [('Sin estrategia', {}), ('Regalías de 80', {'regalias': 80}),
                       ('Regalías + mínimo global 15 %', {'regalias': 80, 'minimo_global': 0.15})]:
    print(f'{nombre:30s} impuesto total = {consolidado(utilidades, tasas, **kwargs)["impuesto"].sum():.1f}')

# %% [markdown]
"""
## Ejercicios

TechGood (sesión 4): la filial de EE. UU. gana 100 millones (tasa 21 %) y la de Bermudas 80
millones (tasa 0 %). EE. UU. paga 80 millones de regalías a Bermudas.

**Ejercicio 1.** ¿Cuál es el nuevo impuesto en EE. UU.?
"""

# %%
impuesto_usa = None  # ← tu cálculo aquí

# %%
comprobar('s36.1', impuesto_usa)

# %% [solucion]
impuesto_usa = (100 - 80) * 0.21

# %% [markdown]
"""
**Ejercicio 2.** Utilidad e impuesto de la filial de Bermudas: `[utilidad, impuesto]`.
"""

# %%
bermudas = None  # ← tu cálculo aquí

# %%
comprobar('s36.2', bermudas)

# %% [solucion]
bermudas = [80 + 80, 0.0]

# %% [markdown]
"""
**Ejercicio 3.** ¿Cuánto ahorra el grupo en impuestos con la estrategia?
"""

# %%
ahorro_grupo = None  # ← tu cálculo aquí

# %%
comprobar('s36.3', ahorro_grupo)

# %% [solucion]
ahorro_grupo = 100 * 0.21 - impuesto_usa

# %% [markdown]
"""
**Ejercicio 4.** Un equipo de 1,000 se deprecia en 5 años en línea recta para la contabilidad y
40 % en el primer año para el fisco. Con tasa de 30 %, ¿cuál es el saldo del DTL al cierre del
año 1?
"""

# %%
dtl_1 = None  # ← tu cálculo aquí

# %%
comprobar('s36.4', dtl_1)

# %% [solucion]
dtl_1 = (1_000 * 0.40 - 1_000 / 5) * 0.30
