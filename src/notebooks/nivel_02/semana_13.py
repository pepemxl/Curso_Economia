# %% [markdown]
"""
# Semana 13 · Anualidades, perpetuidades y sistemas de amortización

Temas: valor presente y futuro de una anualidad (vencida y anticipada), perpetuidades simples y
con crecimiento, y las tablas de amortización francesa, alemana y americana.
"""

# %% [markdown]
"""
## 1. Anualidades

Una serie de $n$ pagos iguales $C$ a tasa $r$:

$$VP = C\,\frac{1 - (1+r)^{-n}}{r} \qquad VF = C\,\frac{(1+r)^n - 1}{r}$$

Si los pagos son al **inicio** de cada periodo (anualidad anticipada), ambos se multiplican por
$(1 + r)$.
"""

# %%
def vp_anualidad(c, r, n, anticipada=False):
    v = c * (1 - (1 + r) ** -n) / r
    return v * (1 + r) if anticipada else v

def vf_anualidad(c, r, n, anticipada=False):
    v = c * ((1 + r) ** n - 1) / r
    return v * (1 + r) if anticipada else v

def pago(vp, r, n):
    """Cuota fija de un préstamo (equivale a PAGO de Excel, con signo positivo)."""
    return vp * r / (1 - (1 + r) ** -n)

# Comprobación: la fórmula coincide con sumar los flujos descontados
flujos = np.full(10, 1_000.0)
suma = (flujos / 1.07 ** np.arange(1, 11)).sum()
print(f'VP fórmula: {dinero(vp_anualidad(1_000, 0.07, 10))}   VP sumando: {dinero(suma)}')
print(f'VP anticipada: {dinero(vp_anualidad(1_000, 0.07, 10, anticipada=True))}')
print(f'Ahorro de $500/mes por 30 años al 0.6 % mensual: {dinero(vf_anualidad(500, 0.006, 360))}')

# %% [markdown]
"""
## 2. Perpetuidades

$$VP = \frac{C}{r} \qquad VP_{crecimiento} = \frac{C_1}{r - g}\quad (r > g)$$

La segunda es la base del **modelo de Gordon** y del **valor terminal** de un DCF.
"""

# %%
c1, r = 100, 0.10
gs = np.linspace(0, 0.09, 91)
fig, ax = plt.subplots()
ax.plot(gs * 100, c1 / (r - gs))
ax.set_yscale('log')
ax.set_title('Perpetuidad creciente: el valor explota cuando g se acerca a r')
limpiar(ax, 'Crecimiento g (%)', 'Valor presente (escala log)', leyenda=False)
plt.show()

# Una perpetuidad es el límite de una anualidad muy larga
for n in [10, 30, 100, 500]:
    print(f'n = {n:>3}: {dinero(vp_anualidad(100, 0.10, n))}  (perpetuidad: {dinero(100 / 0.10)})')

# %% [markdown]
"""
## 3. Tablas de amortización

| Sistema | Cuota | Amortización a capital |
|---|---|---|
| Francés | Fija | Creciente |
| Alemán | Decreciente | Fija ($P/n$) |
| Americano | Sólo intereses; capital al final | Todo en el último periodo |
"""

# %%
def amortizacion(principal, r, n, sistema='frances'):
    filas, saldo = [], principal
    cuota_fija = pago(principal, r, n)
    for t in range(1, n + 1):
        interes = saldo * r
        if sistema == 'frances':
            capital = cuota_fija - interes
        elif sistema == 'aleman':
            capital = principal / n
        elif sistema == 'americano':
            capital = principal if t == n else 0.0
        else:
            raise ValueError(sistema)
        filas.append({'periodo': t, 'saldo inicial': saldo, 'interés': interes,
                      'capital': capital, 'cuota': interes + capital, 'saldo final': saldo - capital})
        saldo -= capital
    return pd.DataFrame(filas).set_index('periodo')

amortizacion(100_000, 0.12, 5, 'frances').round(2)

# %%
comparacion = pd.DataFrame({
    s: amortizacion(100_000, 0.12, 5, s)['cuota'] for s in ['frances', 'aleman', 'americano']
})
fig, ax = plt.subplots()
comparacion.plot.bar(ax=ax, rot=0)
ax.set_title('Cuota por periodo en cada sistema')
limpiar(ax, 'Periodo', '$')
plt.show()
print('Intereses totales pagados:')
print(pd.Series({s: amortizacion(100_000, 0.12, 5, s)['interés'].sum() for s in comparacion}).round(2))

# %% [markdown]
"""
El sistema americano paga **más intereses** porque el saldo nunca baja; el alemán, menos, porque
amortiza capital más rápido al principio.

## 4. Pagar por adelantado

Si después de la cuota 2 se abona un pago extraordinario, se puede **reducir el plazo** o
**reducir la cuota**. Comparamos con el préstamo francés.
"""

# %%
tabla = amortizacion(100_000, 0.12, 5, 'frances')
saldo_2 = tabla.loc[2, 'saldo final'] - 20_000           # abono extra de 20,000
nueva_cuota = pago(saldo_2, 0.12, 3)
n_nuevo = np.log(1 / (1 - saldo_2 * 0.12 / tabla.loc[1, 'cuota'])) / np.log(1.12)
print(f'Saldo tras el abono: {dinero(saldo_2)}')
print(f'Opción A, misma cuota: termina en {n_nuevo:.2f} periodos más')
print(f'Opción B, mismo plazo: nueva cuota {dinero(nueva_cuota)} (antes {dinero(tabla.loc[1, "cuota"])})')

# %% [markdown]
"""
## Ejercicios

**Ejercicio 1.** Una acción preferente paga $8 al año para siempre y se exige 10 %. ¿Cuál es su
precio teórico?
"""

# %%
precio_preferente = None  # ← tu cálculo aquí

# %%
comprobar('s13.1', precio_preferente)

# %% [solucion]
precio_preferente = 8 / 0.10

# %% [markdown]
"""
**Ejercicio 2.** Préstamo de $3,000 al 10 % en 3 cuotas con **sistema alemán**. Responde con la
lista de las 3 cuotas totales.
"""

# %%
cuotas_aleman = None  # ← tu cálculo aquí

# %%
comprobar('s13.2', cuotas_aleman)

# %% [solucion]
cuotas_aleman = amortizacion(3_000, 0.10, 3, 'aleman')['cuota'].tolist()

# %% [markdown]
"""
**Ejercicio 3.** El mismo préstamo con **sistema francés**: ¿cuál es la cuota fija?
"""

# %%
cuota_frances = None  # ← tu cálculo aquí

# %%
comprobar('s13.3', cuota_frances)

# %% [solucion]
cuota_frances = pago(3_000, 0.10, 3)

# %% [markdown]
"""
**Ejercicio 4.** ¿Cuánto **más** interés total se paga con el sistema francés que con el
alemán en ese préstamo?
"""

# %%
interes_extra = None  # ← tu cálculo aquí

# %%
comprobar('s13.4', interes_extra)

# %% [solucion]
interes_extra = (amortizacion(3_000, 0.10, 3, 'frances')['interés'].sum()
                 - amortizacion(3_000, 0.10, 3, 'aleman')['interés'].sum())
