# %% [markdown]
"""
# Semana 28 · Sistema financiero: renta variable, renta fija y divisas

Temas: capitalización de mercado y P/E; precio de un bono, curva precio–rendimiento, YTM,
rendimiento corriente, duración y convexidad; tipos de cambio cruzados y paridad de tasas.
"""

# %%
from scipy.optimize import brentq

# %% [markdown]
"""
## 1. Renta variable: tamaño y valuación relativa

$$\text{Market cap} = \text{Precio} \times \text{Acciones} \qquad
P/E = \frac{\text{Precio}}{EPS} = \frac{\text{Market cap}}{\text{Utilidad neta}}$$
"""

# %%
acciones = pd.DataFrame({
    'precio': [120, 45, 310, 18],
    'acciones (M)': [50, 400, 30, 900],
    'utilidad neta (M)': [200, 1_500, 600, 400],
}, index=['TechGlobal', 'Banco Nacional', 'SaaS Corp', 'Cementera'])
acciones['market cap (M)'] = acciones['precio'] * acciones['acciones (M)']
acciones['EPS'] = acciones['utilidad neta (M)'] / acciones['acciones (M)']
acciones['P/E'] = acciones['precio'] / acciones['EPS']
acciones['rendimiento de utilidades'] = 1 / acciones['P/E']
acciones.round(3)

# %% [markdown]
"""
Un P/E alto significa que el mercado paga mucho por cada peso de utilidad actual: espera
**crecimiento**. Su inverso (*earnings yield*) se puede comparar con la tasa de los bonos.

## 2. El precio de un bono

$$P = \sum_{t=1}^{n} \frac{C}{(1 + y)^t} + \frac{VN}{(1 + y)^n}$$

Si el rendimiento exigido $y$ sube, el precio **baja**.
"""

# %%
def precio_bono(vn, cupon, ytm, n, frecuencia=1):
    c = vn * cupon / frecuencia
    y = ytm / frecuencia
    t = np.arange(1, n * frecuencia + 1)
    return (c / (1 + y) ** t).sum() + vn / (1 + y) ** (n * frecuencia)

def ytm(precio, vn, cupon, n, frecuencia=1):
    return brentq(lambda y: precio_bono(vn, cupon, y, n, frecuencia) - precio, -0.5, 2)

for y in [0.06, 0.08, 0.10]:
    p = precio_bono(1_000, 0.08, y, 10)
    print(f'Cupón 8 %, YTM {y:.0%}: precio {dinero(p)} ({"bajo par" if p < 999.99 else "sobre par" if p > 1_000.01 else "a la par"})')

rendimientos = np.linspace(0.01, 0.20, 100)
fig, ax = plt.subplots()
for n in [2, 10, 30]:
    ax.plot(rendimientos * 100, [precio_bono(1_000, 0.08, y, n) for y in rendimientos], label=f'{n} años')
ax.axhline(1_000, color='gray', linestyle=':')
ax.set_title('Precio frente a rendimiento (cupón 8 %)')
limpiar(ax, 'YTM (%)', 'Precio')
plt.show()

# %% [markdown]
"""
Los bonos **largos** son mucho más sensibles a las tasas. Esa sensibilidad se mide con la
duración.

## 3. Duración y convexidad

* **Duración de Macaulay:** plazo promedio ponderado de los flujos (en años).
* **Duración modificada:** $D_{mod} = D_{mac}/(1 + y)$; cambio porcentual del precio ante
  1 punto de cambio en la tasa: $\Delta P / P \approx -D_{mod}\,\Delta y$.
* **Convexidad:** corrige el error de esa aproximación lineal.
"""

# %%
def duracion_convexidad(vn, cupon, y, n):
    t = np.arange(1, n + 1)
    flujos = np.full(n, vn * cupon)
    flujos[-1] += vn
    vp = flujos / (1 + y) ** t
    precio = vp.sum()
    mac = (t * vp).sum() / precio
    conv = (t * (t + 1) * vp).sum() / (precio * (1 + y) ** 2)
    return precio, mac, mac / (1 + y), conv

precio, mac, mod, conv = duracion_convexidad(1_000, 0.08, 0.08, 10)
print(f'Precio {precio:.2f} | Macaulay {mac:.3f} años | Modificada {mod:.3f} | Convexidad {conv:.2f}')

for dy in [0.01, 0.03, -0.03]:
    real = precio_bono(1_000, 0.08, 0.08 + dy, 10) / precio - 1
    solo_dur = -mod * dy
    con_conv = solo_dur + 0.5 * conv * dy ** 2
    print(f'Δy {dy:+.0%}: real {real:+.2%} | duración {solo_dur:+.2%} | duración + convexidad {con_conv:+.2%}')

# %% [markdown]
"""
## 4. Rendimiento corriente, YTM y rendimiento total
"""

# %%
precio_mercado = 950
print(f'Rendimiento corriente: {pct(80 / precio_mercado)}  (sólo el cupón)')
print(f'YTM: {pct(ytm(precio_mercado, 1_000, 0.08, 10))}  (cupones + ganancia hasta el vencimiento)')

# %% [markdown]
"""
## 5. Divisas: tipos cruzados y paridad cubierta de tasas

Si conoces USD/MXN y EUR/USD, el cruce EUR/MXN sale de multiplicarlos. El **forward** a un año
compensa el diferencial de tasas (si no, habría arbitraje):

$$F = S \times \frac{1 + i_{doméstica}}{1 + i_{extranjera}}$$
"""

# %%
usd_mxn, eur_usd = 18.20, 1.08
print(f'EUR/MXN = {usd_mxn * eur_usd:.4f}')

def forward(spot, i_dom, i_ext, anios=1):
    return spot * ((1 + i_dom) / (1 + i_ext)) ** anios

f = forward(18.20, 0.10, 0.045)
print(f'Forward USD/MXN a 1 año: {f:.4f}  (puntos forward: {f - 18.20:+.4f})')

# %% [markdown]
"""
## Ejercicios

**Ejercicio 1.** TechGlobal tiene 50 millones de acciones a $120 y utilidad neta de 200
millones. Responde `[market cap en millones, P/E]`.
"""

# %%
techglobal = None  # ← tu cálculo aquí

# %%
comprobar('s28.1', techglobal)

# %% [solucion]
techglobal = [120 * 50, 120 / (200 / 50)]

# %% [markdown]
"""
**Ejercicio 2.** Un bono de VN 10,000 vence en 1 año y paga 10,800 en total. Si el mercado exige
12 %, ¿cuánto pagaría hoy un inversionista?
"""

# %%
precio_1_anio = None  # ← tu cálculo aquí

# %%
comprobar('s28.2', precio_1_anio)

# %% [solucion]
precio_1_anio = 10_800 / 1.12

# %% [markdown]
"""
**Ejercicio 3.** Un bono a 5 años con cupón anual de 6 % y VN 1,000 cotiza en 960. ¿Cuál es su
YTM?
"""

# %%
ytm_bono = None  # ← tu cálculo aquí

# %%
comprobar('s28.3', ytm_bono)

# %% [solucion]
ytm_bono = ytm(960, 1_000, 0.06, 5)

# %% [markdown]
"""
**Ejercicio 4.** Calcula la duración **modificada** de un bono a 7 años con cupón anual de 5 % y
YTM de 7 %.
"""

# %%
dur_mod = None  # ← tu cálculo aquí

# %%
comprobar('s28.4', dur_mod)

# %% [solucion]
dur_mod = duracion_convexidad(1_000, 0.05, 0.07, 7)[2]
