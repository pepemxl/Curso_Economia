# %% [markdown]
"""
# Semana 35 · Impuestos corporativos, IVA y su impacto en los flujos de caja

Temas: tasa marginal frente a efectiva, la mecánica del IVA en una cadena de producción, los
impuestos en el FCFF, el escudo fiscal de la depreciación y de la deuda, y cómo el método de
depreciación cambia el valor presente de los impuestos.
"""

# %% [markdown]
"""
## 1. Tasa marginal frente a tasa efectiva

Con tarifas progresivas (como el ISR de personas físicas), la tasa **marginal** es la del último
peso ganado; la **efectiva** es el impuesto total entre el ingreso. Usamos una tabla
ilustrativa.
"""

# %%
tarifa = pd.DataFrame({'limite_inferior': [0, 100_000, 300_000, 800_000, 2_000_000],
                       'tasa': [0.05, 0.15, 0.25, 0.32, 0.35]})

def impuesto_progresivo(ingreso):
    total = 0.0
    limites = list(tarifa['limite_inferior']) + [np.inf]
    for i, tasa in enumerate(tarifa['tasa']):
        tramo = min(ingreso, limites[i + 1]) - limites[i]
        if tramo > 0:
            total += tramo * tasa
    return total

ingresos = np.linspace(10_000, 3_000_000, 300)
efectiva = [impuesto_progresivo(x) / x for x in ingresos]
marginal = [tarifa['tasa'][tarifa['limite_inferior'] <= x].iloc[-1] for x in ingresos]
fig, ax = plt.subplots()
ax.step(ingresos / 1e3, np.array(marginal) * 100, where='post', label='Tasa marginal')
ax.plot(ingresos / 1e3, np.array(efectiva) * 100, label='Tasa efectiva')
ax.set_title('La tasa efectiva siempre queda por debajo de la marginal')
limpiar(ax, 'Ingreso (miles)', '%')
plt.show()

# %% [markdown]
"""
## 2. El IVA en una cadena de producción

Cada etapa **cobra** IVA sobre su venta (trasladado) y **acredita** el que pagó en sus compras.
Sólo entrega al fisco la diferencia: en total se recauda el IVA del precio final, aunque
ninguna etapa lo pagó completo.
"""

# %%
iva = 0.16
cadena = pd.DataFrame({'venta sin IVA': [200, 500, 800, 1_000]},
                      index=['Agricultor', 'Molino', 'Panificadora', 'Supermercado'])
cadena['compra sin IVA'] = [0, *cadena['venta sin IVA'][:-1]]
cadena['valor agregado'] = cadena['venta sin IVA'] - cadena['compra sin IVA']
cadena['IVA trasladado'] = cadena['venta sin IVA'] * iva
cadena['IVA acreditable'] = cadena['compra sin IVA'] * iva
cadena['IVA a pagar'] = cadena['IVA trasladado'] - cadena['IVA acreditable']
display(cadena)
print(f'Recaudación total {cadena["IVA a pagar"].sum():.0f} = 16 % del precio final ({0.16 * 1_000:.0f})')

# %% [markdown]
"""
El IVA no es un costo para la empresa (lo cobra y lo entrega), así que **no entra al FCFF**.
Pero sí afecta a la **caja**: si la empresa cobra a 60 días y paga el IVA al mes siguiente,
financia al fisco.

## 3. Impuestos en el flujo de caja libre

$$FCFF = EBIT(1 - t) + D\&A - CapEx - \Delta CTN$$

La depreciación no es salida de caja, pero **reduce los impuestos**: su escudo fiscal vale
$D\&A \times t$.
"""

# %%
def fcff(ebit, da, capex, delta_ctn, t):
    nopat = ebit * (1 - t)
    return pd.Series({'NOPAT': nopat, '(+) D&A': da, '(−) CapEx': -capex,
                      '(−) Δ CTN': -delta_ctn, 'FCFF': nopat + da - capex - delta_ctn,
                      'Escudo fiscal de la D&A': da * t})

pd.DataFrame({t: fcff(1_000, 300, 400, 100, t) for t in [0.20, 0.30, 0.35]})

# %% [markdown]
"""
## 4. Depreciación acelerada: mismo total, distinto valor presente

La depreciación acelerada no cambia el impuesto total, sólo lo **difiere**. Como el dinero
vale más hoy, el valor presente del escudo fiscal sube.
"""

# %%
costo, vida, t, tasa = 1_000_000, 5, 0.30, 0.10

lineal = np.full(vida, costo / vida)
suma_digitos = np.arange(vida, 0, -1) / np.arange(1, vida + 1).sum() * costo
saldo_doble = []
saldo = costo
for anio in range(vida):
    d = saldo * 2 / vida if anio < vida - 1 else saldo
    saldo_doble.append(d)
    saldo -= d

metodos = pd.DataFrame({'Línea recta': lineal, 'Suma de dígitos': suma_digitos,
                        'Saldo doble decreciente': saldo_doble}, index=range(1, vida + 1))
factores = 1 / (1 + tasa) ** metodos.index.to_numpy()
vp_escudo = (metodos.mul(t).mul(factores, axis=0)).sum()
display(metodos.round(0))
vp_escudo.map(lambda x: dinero(x, 0))

# %% [markdown]
"""
## Ejercicios

GreenSolar (sesión 4): EBIT 2,000,000; depreciación 500,000; intereses 200,000; CapEx 800,000;
aumento de capital de trabajo 300,000; impuesto 20 %.

**Ejercicio 1.** Calcula el NOPAT.
"""

# %%
nopat_gs = None  # ← tu cálculo aquí

# %%
comprobar('s35.1', nopat_gs)

# %% [solucion]
nopat_gs = 2_000_000 * (1 - 0.20)

# %% [markdown]
"""
**Ejercicio 2.** Valor del escudo fiscal de la depreciación en el año.
"""

# %%
escudo_dep = None  # ← tu cálculo aquí

# %%
comprobar('s35.2', escudo_dep)

# %% [solucion]
escudo_dep = 500_000 * 0.20

# %% [markdown]
"""
**Ejercicio 3.** Calcula el FCFF.
"""

# %%
fcff_gs = None  # ← tu cálculo aquí

# %%
comprobar('s35.3', fcff_gs)

# %% [solucion]
fcff_gs = fcff(2_000_000, 500_000, 800_000, 300_000, 0.20)['FCFF']

# %% [markdown]
"""
**Ejercicio 4.** Una empresa vendió 1,000,000 más IVA (16 %) y compró insumos por 600,000 más
IVA. ¿Cuánto IVA debe pagar al fisco?
"""

# %%
iva_a_pagar = None  # ← tu cálculo aquí

# %%
comprobar('s35.4', iva_a_pagar)

# %% [solucion]
iva_a_pagar = 1_000_000 * 0.16 - 600_000 * 0.16
