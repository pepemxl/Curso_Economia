# %% [markdown]
"""
# Semana 30 · Derivados: forwards, futuros, opciones y swaps

Temas: precio forward por no arbitraje, liquidación diaria de un futuro, perfiles de pago de
opciones y estrategias (put protector, covered call), Black-Scholes, paridad put-call y la
valuación de un swap de tasas.
"""

# %%
from scipy import stats

# %% [markdown]
"""
## 1. Precio forward

Comprar el activo hoy y guardarlo debe costar lo mismo que pactar un forward. Con tasa $r$ y
rendimiento por dividendos $q$:

$$F = S_0 \frac{(1 + r)^T}{(1 + q)^T}$$
"""

# %%
def precio_forward(s, r, q, t):
    return s * ((1 + r) / (1 + q)) ** t

for t in [0.25, 0.5, 1, 2]:
    print(f'T = {t:>4}: F = {precio_forward(100, 0.05, 0.02, t):.3f}')

# %% [markdown]
"""
## 2. Futuros: la liquidación diaria (*mark to market*)

A diferencia del forward, el futuro se liquida **todos los días** contra una cuenta de margen.
Si el saldo cae por debajo del margen de mantenimiento, llega una **llamada de margen**.
"""

# %%
rng = np.random.default_rng(30)
precios = 4_500 * np.cumprod(1 + rng.normal(-0.002, 0.012, 15))
precios = np.insert(precios, 0, 4_500)
contratos, multiplicador = 2, 50          # comprador (largo)
margen_inicial, margen_mant = 30_000, 22_000

saldo, filas = margen_inicial, []
for dia in range(1, len(precios)):
    pyg = (precios[dia] - precios[dia - 1]) * multiplicador * contratos
    saldo += pyg
    llamada = margen_inicial - saldo if saldo < margen_mant else 0.0
    filas.append({'día': dia, 'precio': precios[dia], 'P&G del día': pyg,
                  'saldo': saldo, 'llamada de margen': llamada})
    saldo += llamada
pd.DataFrame(filas).set_index('día').round(1)

# %% [markdown]
"""
## 3. Opciones: perfiles de pago

| | Paga al vencimiento |
|---|---|
| Call largo | $\max(S_T - K, 0) - \text{prima}$ |
| Put largo | $\max(K - S_T, 0) - \text{prima}$ |
"""

# %%
S = np.linspace(3_800, 5_200, 300)
K_put, prima_put = 4_400, 50
K_call, prima_call = 4_700, 40

accion = S - 4_500
put_largo = np.maximum(K_put - S, 0) - prima_put
call_corto = -(np.maximum(S - K_call, 0) - prima_call)

fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
axes[0].plot(S, accion, '--', label='Índice solo')
axes[0].plot(S, put_largo, ':', label='Put comprado')
axes[0].plot(S, accion + put_largo, linewidth=3, label='Put protector')
axes[0].set_title('Put protector: un seguro con deducible')
axes[1].plot(S, accion, '--', label='Índice solo')
axes[1].plot(S, call_corto, ':', label='Call vendido')
axes[1].plot(S, accion + call_corto, linewidth=3, label='Covered call')
axes[1].set_title('Covered call: cobra prima, renuncia al alza')
for ax in axes:
    ax.axhline(0, color='black', linewidth=0.8)
    limpiar(ax, 'Índice al vencimiento', 'Ganancia (puntos)')
plt.show()

# %% [markdown]
"""
## 4. Black-Scholes

$$C = S N(d_1) - K e^{-rT} N(d_2) \qquad P = K e^{-rT} N(-d_2) - S N(-d_1)$$
$$d_1 = \frac{\ln(S/K) + (r + \sigma^2/2)T}{\sigma\sqrt T} \qquad d_2 = d_1 - \sigma\sqrt T$$
"""

# %%
def black_scholes(s, k, r, sigma, t, tipo='call'):
    d1 = (np.log(s / k) + (r + sigma ** 2 / 2) * t) / (sigma * np.sqrt(t))
    d2 = d1 - sigma * np.sqrt(t)
    if tipo == 'call':
        return s * stats.norm.cdf(d1) - k * np.exp(-r * t) * stats.norm.cdf(d2)
    return k * np.exp(-r * t) * stats.norm.cdf(-d2) - s * stats.norm.cdf(-d1)

c = black_scholes(100, 100, 0.05, 0.20, 1)
p = black_scholes(100, 100, 0.05, 0.20, 1, 'put')
print(f'Call = {c:.4f}   Put = {p:.4f}')
print(f'Paridad put-call: C − P = {c - p:.4f}  y  S − K e^(−rT) = {100 - 100 * np.exp(-0.05):.4f}')

# La volatilidad es el insumo que más mueve el precio de una opción
sigmas = np.linspace(0.05, 0.6, 50)
fig, ax = plt.subplots()
ax.plot(sigmas * 100, black_scholes(100, 100, 0.05, sigmas, 1), label='Call')
ax.plot(sigmas * 100, black_scholes(100, 100, 0.05, sigmas, 1, 'put'), label='Put')
ax.set_title('Precio de la opción según la volatilidad (S = K = 100)')
limpiar(ax, 'Volatilidad (%)', 'Precio')
plt.show()

# %% [markdown]
"""
### Comprobación por Monte Carlo

El precio de Black-Scholes es el valor esperado descontado del pago, bajo una distribución
lognormal del precio. Lo verificamos simulando.
"""

# %%
z = rng.standard_normal(200_000)
st = 100 * np.exp((0.05 - 0.2 ** 2 / 2) + 0.2 * z)
print(f'Call por simulación: {np.exp(-0.05) * np.maximum(st - 100, 0).mean():.4f}  (fórmula {c:.4f})')

# %% [markdown]
"""
## 5. Un swap de tasas

Una empresa paga **fija** 7 % y recibe **variable** sobre 10 millones. El swap vale la
diferencia entre el valor de la pata variable (≈ par al inicio de cada periodo) y el de la pata
fija, descontadas con la curva actual.
"""

# %%
nocional = 10_000_000
curva = pd.Series([0.060, 0.064, 0.067, 0.069, 0.070], index=[1, 2, 3, 4, 5])    # tasas cero
factores = 1 / (1 + curva) ** curva.index

pata_fija = (0.07 * nocional * factores).sum() + nocional * factores.iloc[-1]
pata_variable = nocional             # un bono flotante vale par en la fecha de reajuste
tasa_swap = (1 - factores.iloc[-1]) / factores.sum()
print(f'Valor para quien paga fija: {dinero(pata_variable - pata_fija, 0)}')
print(f'Tasa swap de mercado (valor cero): {tasa_swap:.4%}')

# %% [markdown]
"""
## Ejercicios

Un fondo compra 10 puts sobre el S&P 500 (sesión 4): índice en 4,500, strike 4,400, prima de 50
puntos, multiplicador 100.

**Ejercicio 1.** ¿Cuánto pagó en total por las opciones?
"""

# %%
prima_total = None  # ← tu cálculo aquí

# %%
comprobar('s30.1', prima_total)

# %% [solucion]
prima_total = 50 * 100 * 10

# %% [markdown]
"""
**Ejercicio 2.** Si al vencimiento el índice está en 4,200: `[pago bruto, ganancia neta]`.
"""

# %%
resultado_put = None  # ← tu cálculo aquí

# %%
comprobar('s30.2', resultado_put)

# %% [solucion]
pago_bruto = max(4_400 - 4_200, 0) * 100 * 10
resultado_put = [pago_bruto, pago_bruto - prima_total]

# %% [markdown]
"""
**Ejercicio 3.** Precio forward a 1 año de una acción en $100, con tasa de 5 % y dividendos de
2 % (capitalización anual).
"""

# %%
forward_1 = None  # ← tu cálculo aquí

# %%
comprobar('s30.3', forward_1)

# %% [solucion]
forward_1 = precio_forward(100, 0.05, 0.02, 1)

# %% [markdown]
"""
**Ejercicio 4.** Precio de Black-Scholes de un **put** con $S = 4{,}500$, $K = 4{,}400$,
$r = 5\%$, $\sigma = 18\%$ y $T = 0.25$ años (en puntos del índice).
"""

# %%
put_bs = None  # ← tu cálculo aquí

# %%
comprobar('s30.4', put_bs)

# %% [solucion]
put_bs = black_scholes(4_500, 4_400, 0.05, 0.18, 0.25, 'put')
