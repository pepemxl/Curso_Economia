# %% [markdown]
"""
# Semana 23 · Capital de trabajo y análisis de quiebra (Altman Z-Score)

Temas: días de inventario, cobro y pago; ciclo de conversión de efectivo; cuánta caja libera
mejorar los días; el Z-Score de Altman y sus variantes, y su evolución en el tiempo.
"""

# %% [markdown]
"""
## 1. El ciclo de conversión de efectivo (CCC)

$$CCC = DIO + DSO - DPO$$

* **DIO** (días de inventario) $= 365 \times Inventario / Costo\ de\ ventas$
* **DSO** (días de cobro) $= 365 \times Cuentas\ por\ cobrar / Ventas$
* **DPO** (días de pago) $= 365 \times Proveedores / Costo\ de\ ventas$

Es el número de días que la empresa financia su operación con su propio dinero.
"""

# %%
def ciclo(ventas, costo, inventario, cxc, proveedores):
    dio = 365 * inventario / costo
    dso = 365 * cxc / ventas
    dpo = 365 * proveedores / costo
    return pd.Series({'DIO': dio, 'DSO': dso, 'DPO': dpo, 'CCC': dio + dso - dpo})

empresas = pd.DataFrame({
    'Manufactura': ciclo(ventas=10_000, costo=7_000, inventario=1_800, cxc=1_600, proveedores=900),
    'Supermercado': ciclo(ventas=10_000, costo=8_000, inventario=700, cxc=100, proveedores=1_300),
    'Software B2B': ciclo(ventas=10_000, costo=2_500, inventario=0, cxc=2_200, proveedores=150),
}).T
empresas.round(1)

# %% [markdown]
"""
Un supermercado tiene un CCC **negativo**: cobra al contado y paga a sus proveedores semanas
después. Sus proveedores financian su crecimiento.

### ¿Cuánta caja libera mejorar los días?

Cada día de ventas (o de costo) atrapado en capital de trabajo es dinero que no está en caja.
"""

# %%
ventas, costo = 10_000, 7_000
mejoras = pd.Series({
    'Cobrar 10 días antes (DSO −10)': 10 * ventas / 365,
    'Rotar inventario 15 días más rápido (DIO −15)': 15 * costo / 365,
    'Pagar 7 días después (DPO +7)': 7 * costo / 365,
})
mejoras['Total liberado'] = mejoras.sum()
mejoras.round(1)

# %% [markdown]
"""
## 2. El Z-Score de Altman

Para empresas manufactureras que cotizan en bolsa:

$$Z = 1.2X_1 + 1.4X_2 + 3.3X_3 + 0.6X_4 + 1.0X_5$$

| | Ratio |
|---|---|
| $X_1$ | Capital de trabajo / Activos totales |
| $X_2$ | Utilidades retenidas / Activos totales |
| $X_3$ | EBIT / Activos totales |
| $X_4$ | Valor de mercado del patrimonio / Pasivos totales |
| $X_5$ | Ventas / Activos totales |

Zonas: **segura** $Z > 2.99$, **gris** $1.81 \le Z \le 2.99$, **peligro** $Z < 1.81$.
"""

# %%
def altman(activos, pasivos, capital_trabajo, utilidades_retenidas, ebit, ventas, valor_mercado):
    x = np.array([capital_trabajo, utilidades_retenidas, ebit, 0.0, ventas]) / activos
    x[3] = valor_mercado / pasivos
    z = np.dot([1.2, 1.4, 3.3, 0.6, 1.0], x)
    return x, z

def zona(z, segura=2.99, peligro=1.81):
    return 'segura' if z > segura else 'peligro' if z < peligro else 'gris'

x, z = altman(activos=10_000, pasivos=5_000, capital_trabajo=1_500, utilidades_retenidas=3_000,
              ebit=1_200, ventas=12_000, valor_mercado=9_000)
print('X =', x.round(3), f'-> Z = {z:.2f} ({zona(z)})')

# %% [markdown]
"""
### Variantes del modelo

* **Z'** (empresas privadas): usa valor **en libros** del patrimonio en $X_4$; coeficientes
  0.717, 0.847, 3.107, 0.420, 0.998; zonas 1.23 y 2.90.
* **Z''** (no manufactureras y mercados emergentes): sin $X_5$; coeficientes 6.56, 3.26,
  6.72, 1.05; zonas 1.10 y 2.60.
"""

# %%
def altman_z2(activos, pasivos, capital_trabajo, utilidades_retenidas, ebit, patrimonio_libros):
    x = np.array([capital_trabajo, utilidades_retenidas, ebit]) / activos
    x4 = patrimonio_libros / pasivos
    return np.dot([6.56, 3.26, 6.72, 1.05], [*x, x4])

z2 = altman_z2(activos=10_000, pasivos=5_000, capital_trabajo=1_500, utilidades_retenidas=3_000,
               ebit=1_200, patrimonio_libros=5_000)
print(f"Z'' = {z2:.2f} ({zona(z2, segura=2.60, peligro=1.10)})")

# %% [markdown]
"""
## 3. El Z-Score en el tiempo

Un solo valor es una foto; la **tendencia** es la película. Una empresa que se desliza de la
zona segura a la gris en tres años merece más atención que una estable en gris.
"""

# %%
historia = pd.DataFrame({
    'activos': [9_000, 9_600, 10_400, 11_000, 11_300],
    'pasivos': [4_000, 4_700, 5_900, 7_000, 7_900],
    'capital_trabajo': [1_600, 1_400, 1_000, 600, 300],
    'utilidades_retenidas': [3_200, 3_300, 3_250, 3_000, 2_600],
    'ebit': [1_300, 1_150, 800, 450, 200],
    'ventas': [11_000, 11_500, 11_200, 10_600, 10_000],
    'valor_mercado': [12_000, 10_500, 7_000, 4_200, 2_800],
}, index=range(2020, 2025))
historia['Z'] = [altman(**fila)[1] for fila in historia.to_dict('records')]

fig, ax = plt.subplots()
ax.plot(historia.index, historia['Z'], marker='o', color='#9467bd', label='Z-Score')
ax.axhspan(2.99, max(5, historia['Z'].max() + 0.3), color='#2ca02c', alpha=0.1, label='Segura')
ax.axhspan(1.81, 2.99, color='#ff7f0e', alpha=0.1, label='Gris')
ax.axhspan(0, 1.81, color='#d62728', alpha=0.1, label='Peligro')
ax.set_title('Trayectoria del Z-Score')
limpiar(ax, 'Año', 'Z')
plt.show()

# %% [markdown]
"""
## Ejercicios

FragileMold (sesión 4): activos 5,000; pasivos 3,500; capital de trabajo 500; utilidades
retenidas 800; EBIT 300; ventas 6,000; 100 acciones a $10.

**Ejercicio 1.** Calcula los cinco componentes `[X1, X2, X3, X4, X5]`.
"""

# %%
componentes = None  # ← tu cálculo aquí

# %%
comprobar('s23.1', componentes)

# %% [solucion]
componentes, _ = altman(activos=5_000, pasivos=3_500, capital_trabajo=500, utilidades_retenidas=800,
                        ebit=300, ventas=6_000, valor_mercado=10 * 100)

# %% [markdown]
"""
**Ejercicio 2.** Calcula el Z-Score.
"""

# %%
z_fragilemold = None  # ← tu cálculo aquí

# %%
comprobar('s23.2', z_fragilemold)

# %% [solucion]
_, z_fragilemold = altman(activos=5_000, pasivos=3_500, capital_trabajo=500, utilidades_retenidas=800,
                         ebit=300, ventas=6_000, valor_mercado=10 * 100)

# %% [markdown]
"""
**Ejercicio 3.** ¿En qué zona está? Responde `'segura'`, `'gris'` o `'peligro'`.
"""

# %%
zona_fragilemold = None  # ← tu cálculo aquí

# %%
comprobar('s23.3', zona_fragilemold)

# %% [solucion]
zona_fragilemold = zona(z_fragilemold)

# %% [markdown]
"""
**Ejercicio 4.** Una empresa vende 36,500 al año con costo de ventas de 25,550; tiene
inventario 4,200, cuentas por cobrar 5,000 y proveedores 2,800. Calcula su ciclo de conversión
de efectivo en días.
"""

# %%
ccc = None  # ← tu cálculo aquí

# %%
comprobar('s23.4', ccc)

# %% [solucion]
ccc = ciclo(ventas=36_500, costo=25_550, inventario=4_200, cxc=5_000, proveedores=2_800)['CCC']
