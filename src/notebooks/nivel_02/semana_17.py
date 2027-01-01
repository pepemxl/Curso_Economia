# %% [markdown]
"""
# Semana 17 · Las funciones financieras de Excel, en Python

Temas: VNA y su trampa del año 0, TIR, TIR.NO.PER (XIRR), PAGO y las búsquedas BUSCARV /
BUSCARX. Programarlas a mano es la mejor forma de saber qué hace cada una.
"""

# %%
from scipy.optimize import brentq

# %% [markdown]
"""
## 1. VNA de Excel y su trampa

La función `VNA(tasa; flujos)` de Excel **descuenta el primer flujo un periodo**. Si incluyes la
inversión del año 0 dentro del rango, el resultado queda dividido entre $(1 + r)$. Lo correcto:
`=VNA(tasa; año1:añoN) + año0`.
"""

# %%
def vna_excel(tasa, flujos):
    """Réplica exacta de VNA: el primer flujo ya se descuenta un periodo."""
    flujos = np.asarray(flujos, dtype=float)
    return (flujos / (1 + tasa) ** np.arange(1, len(flujos) + 1)).sum()

def vpn(tasa, flujos):
    """VPN correcto: el primer flujo es el año 0."""
    flujos = np.asarray(flujos, dtype=float)
    return (flujos / (1 + tasa) ** np.arange(len(flujos))).sum()

startup = [-500_000, 120_000, 180_000, 250_000, 300_000]
print(f'VPN correcto:                 {dinero(vpn(0.15, startup))}')
print(f'VNA(año1:año4) + año0:        {dinero(vna_excel(0.15, startup[1:]) + startup[0])}')
print(f'VNA(año0:año4)  <- la trampa: {dinero(vna_excel(0.15, startup))}')

# %% [markdown]
"""
## 2. TIR: la tasa que hace VPN = 0

No tiene fórmula cerrada: se busca numéricamente. `brentq` encuentra la raíz dentro de un
intervalo donde el VPN cambia de signo.
"""

# %%
def tir(flujos, a=-0.99, b=10.0):
    return brentq(lambda r: vpn(r, flujos), a, b)

tasas = np.linspace(0, 0.5, 200)
fig, ax = plt.subplots()
ax.plot(tasas * 100, [vpn(r, startup) for r in tasas])
ax.axhline(0, color='black', linewidth=0.8)
ax.axvline(tir(startup) * 100, color='#2ca02c', linestyle=':', label=f'TIR = {tir(startup):.2%}')
ax.set_title('Perfil del VPN de la startup')
limpiar(ax, 'Tasa de descuento (%)', 'VPN ($)')
plt.show()

# %% [markdown]
"""
### Cuando hay más de una TIR

Con flujos que cambian de signo más de una vez (por ejemplo, un costo de cierre al final) puede
haber **varias** TIR. Por eso el VPN es el criterio principal.
"""

# %%
mina = [-1_000, 3_600, -4_310, 1_716]
# Resolvemos VPN(r) = 0 buscando cambios de signo en una rejilla fina
rejilla = np.linspace(0.00005, 0.99995, 10_000)
valores = np.array([vpn(r, mina) for r in rejilla])
cambios = np.where(np.sign(valores[:-1]) != np.sign(valores[1:]))[0]
print('TIR encontradas:', [f'{brentq(lambda r: vpn(r, mina), rejilla[i], rejilla[i + 1]):.2%}' for i in cambios])

# %% [markdown]
"""
## 3. TIR.NO.PER (XIRR): flujos en fechas irregulares

Descuenta cada flujo por los días transcurridos sobre una base de 365:

$$\sum_i \frac{F_i}{(1 + r)^{(d_i - d_0)/365}} = 0$$
"""

# %%
def xnpv(tasa, flujos, fechas):
    fechas = pd.to_datetime(fechas)
    anios = (fechas - fechas[0]).days.to_numpy() / 365
    return (np.asarray(flujos) / (1 + tasa) ** anios).sum()

def xirr(flujos, fechas):
    return brentq(lambda r: xnpv(r, flujos, fechas), -0.99, 10)

flujos = [-10_000, 2_750, 4_250, 3_250, 2_750]
fechas = ['2024-01-01', '2024-03-01', '2024-10-30', '2025-02-15', '2025-04-01']
print(f'XIRR = {xirr(flujos, fechas):.4%}')

# %% [markdown]
"""
## 4. PAGO (PMT)

`=PAGO(tasa; nper; va)` devuelve la cuota con signo negativo (es una salida). Aquí la damos
positiva.
"""

# %%
def pago(tasa, nper, va, vf=0, anticipado=False):
    if tasa == 0:
        return (va + vf) / nper
    factor = (1 + tasa) ** nper
    cuota = (va * factor + vf) * tasa / (factor - 1)
    return cuota / (1 + tasa) if anticipado else cuota

print(f'Hipoteca de $2,000,000 a 20 años, 10 % anual pagadero mensual: {dinero(pago(0.10 / 12, 240, 2_000_000))}')
print(f'Préstamo de $50,000 a 3 años al 18 %:                           {dinero(pago(0.18, 3, 50_000))}')

# %% [markdown]
"""
## 5. BUSCARV, ÍNDICE+COINCIDIR y BUSCARX con pandas

En pandas, las búsquedas se hacen con `map` (una columna) o `merge` (varias). A diferencia de
BUSCARV, nunca dependen de la posición de las columnas.
"""

# %%
catalogo = pd.DataFrame({'sku': ['A10', 'B20', 'C30', 'D40'],
                         'producto': ['Laptop', 'Monitor', 'Teclado', 'Mouse'],
                         'precio': [18_000, 4_500, 900, 350]})
ventas = pd.DataFrame({'sku': ['B20', 'A10', 'D40', 'X99', 'B20'], 'unidades': [3, 1, 10, 2, 1]})

# BUSCARV(sku; catálogo; 3; FALSO) con valor por defecto (como el 4.º argumento de BUSCARX)
ventas['precio'] = ventas['sku'].map(catalogo.set_index('sku')['precio']).fillna(0)
ventas['importe'] = ventas['precio'] * ventas['unidades']

# Búsqueda "aproximada" (BUSCARV con VERDADERO): tabla de comisiones por tramos
tramos = pd.DataFrame({'desde': [0, 10_000, 50_000], 'comisión': [0.02, 0.035, 0.05]})
# searchsorted busca el último tramo cuyo "desde" no supera el importe
tramo = np.searchsorted(tramos['desde'], ventas['importe'], side='right') - 1
ventas['comisión'] = tramos['comisión'].to_numpy()[tramo]
ventas

# %% [markdown]
"""
## Ejercicios

Proyecto inmobiliario (sesión 4): terreno −2,000,000 (año 0); construcción −3,000,000 (año 1);
ventas +3,500,000 (año 2) y +3,800,000 (año 3); costo de capital 12 %.

**Ejercicio 1.** Calcula el VPN correcto del proyecto.
"""

# %%
inmobiliario = [-2_000_000, -3_000_000, 3_500_000, 3_800_000]

vpn_inmobiliario = None  # ← tu cálculo aquí

# %%
comprobar('s17.1', vpn_inmobiliario)

# %% [solucion]
vpn_inmobiliario = vpn(0.12, inmobiliario)

# %% [markdown]
"""
**Ejercicio 2.** ¿Qué resultado daría la trampa `=VNA(12%; año0:año3)`?
"""

# %%
vna_trampa = None  # ← tu cálculo aquí

# %%
comprobar('s17.2', vna_trampa)

# %% [solucion]
vna_trampa = vna_excel(0.12, inmobiliario)

# %% [markdown]
"""
**Ejercicio 3.** Calcula la TIR del proyecto.
"""

# %%
tir_inmobiliario = None  # ← tu cálculo aquí

# %%
comprobar('s17.3', tir_inmobiliario)

# %% [solucion]
tir_inmobiliario = tir(inmobiliario)

# %% [markdown]
"""
**Ejercicio 4.** Préstamo puente de $3,000,000 al 15 % anual a 3 años: ¿cuál es la cuota anual?
"""

# %%
cuota_puente = None  # ← tu cálculo aquí

# %%
comprobar('s17.4', cuota_puente)

# %% [solucion]
cuota_puente = pago(0.15, 3, 3_000_000)
