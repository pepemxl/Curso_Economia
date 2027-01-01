# %% [markdown]
"""
# Semana 29 · Las bolsas de valores y la formación de precios

Temas: el libro de órdenes, órdenes a mercado y limitadas, cómo una orden grande "camina" el
libro, precio promedio y *slippage*, el spread y el costo total de operar.
"""

# %% [markdown]
"""
## 1. El libro de órdenes

Del lado de la **compra** (*bid*) están las órdenes limitadas de quien quiere comprar, de mayor a
menor precio; del lado de la **venta** (*ask*), las de quien quiere vender, de menor a mayor.
"""

# %%
bids = pd.DataFrame({'precio': [50.00, 49.95, 49.90, 49.85], 'cantidad': [2_000, 3_000, 5_000, 4_000]})
asks = pd.DataFrame({'precio': [50.10, 50.15, 50.20, 50.30], 'cantidad': [1_000, 4_000, 3_000, 6_000]})

mejor_bid, mejor_ask = bids['precio'].max(), asks['precio'].min()
medio = (mejor_bid + mejor_ask) / 2
print(f'Mejor bid {mejor_bid:.2f} | mejor ask {mejor_ask:.2f} | spread {mejor_ask - mejor_bid:.2f} '
      f'({(mejor_ask - mejor_bid) / medio:.3%} del precio medio)')

fig, ax = plt.subplots()
ax.barh(bids['precio'], bids['cantidad'], height=0.03, color='#2ca02c', label='Bid (compra)')
ax.barh(asks['precio'], asks['cantidad'], height=0.03, color='#d62728', label='Ask (venta)')
ax.axhline(medio, color='gray', linestyle=':', label='Precio medio')
ax.set_title('Profundidad del libro de órdenes')
limpiar(ax, 'Cantidad', 'Precio')
plt.show()

# %% [markdown]
"""
## 2. Una orden a mercado camina el libro

Una compra a mercado se ejecuta contra los asks en orden de precio hasta completarse. Cuanto
más grande la orden, peor el precio promedio.
"""

# %%
def ejecutar_mercado(libro, cantidad):
    """Devuelve las ejecuciones (precio, cantidad) y el precio promedio."""
    pendiente, fills = cantidad, []
    for _, nivel in libro.sort_values('precio').iterrows():
        if pendiente <= 0:
            break
        q = min(pendiente, nivel['cantidad'])
        fills.append((nivel['precio'], q))
        pendiente -= q
    if pendiente > 0:
        raise ValueError(f'No hay suficiente liquidez: faltan {pendiente} acciones')
    fills = pd.DataFrame(fills, columns=['precio', 'cantidad'])
    promedio = (fills['precio'] * fills['cantidad']).sum() / fills['cantidad'].sum()
    return fills, promedio

fills, promedio = ejecutar_mercado(asks, 6_500)
print(fills)
print(f'\nPrecio promedio: {promedio:.4f}  | slippage frente al mejor ask: '
      f'{dinero((promedio - mejor_ask) * 6_500)}')

tamanos = np.arange(500, 14_001, 500)
impacto = [ejecutar_mercado(asks, q)[1] / mejor_ask - 1 for q in tamanos]
fig, ax = plt.subplots()
ax.step(tamanos, np.array(impacto) * 10_000, where='post')
ax.set_title('Impacto en precio según el tamaño de la orden')
limpiar(ax, 'Acciones compradas', 'Slippage (puntos base)', leyenda=False)
plt.show()

# %% [markdown]
"""
## 3. Una orden limitada

Una orden limitada de compra a un precio **menor** que el mejor ask no se ejecuta: entra al
libro como el nuevo mejor bid (si es mayor que el bid actual) y espera.
"""

# %%
def enviar_limite_compra(bids, asks, precio, cantidad):
    if precio >= asks['precio'].min():
        ejecutables = asks[asks['precio'] <= precio]
        return 'se ejecuta (total o parcialmente) contra el ask', ejecutables
    nuevo = pd.concat([bids, pd.DataFrame({'precio': [precio], 'cantidad': [cantidad]})])
    nuevo = nuevo.sort_values('precio', ascending=False).reset_index(drop=True)
    return 'queda en el libro', nuevo

estado, libro = enviar_limite_compra(bids, asks, 50.05, 1_500)
print(estado)
libro.head(3)

# %% [markdown]
"""
## 4. El costo total de operar

Comisión explícita + mitad del spread (cruzarlo) + impacto en precio. En operaciones
frecuentes, los costos ocultos suelen ser mayores que la comisión.
"""

# %%
def costo_total(cantidad, libro_asks, comision_pct=0.0025, iva=0.16):
    _, prom = ejecutar_mercado(libro_asks, cantidad)
    valor = prom * cantidad
    return pd.Series({
        'Comisión + IVA': valor * comision_pct * (1 + iva),
        'Medio spread': (mejor_ask - medio) * cantidad,
        'Impacto (slippage)': (prom - mejor_ask) * cantidad,
    })

costos = pd.DataFrame({q: costo_total(q, asks) for q in [500, 3_000, 10_000]}).T
costos['Total'] = costos.sum(axis=1)
costos['% del monto'] = costos['Total'] / (costos.index * medio)
costos.round(2)

# %% [markdown]
"""
## Ejercicios

Libro de BlueChip Inc. (sesión 4): Bid 2,000 @ 50.00 y 3,000 @ 49.95; Ask 1,000 @ 50.10 y
4,000 @ 50.15.
"""

# %%
bids_bc = pd.DataFrame({'precio': [50.00, 49.95], 'cantidad': [2_000, 3_000]})
asks_bc = pd.DataFrame({'precio': [50.10, 50.15], 'cantidad': [1_000, 4_000]})

# %% [markdown]
"""
**Ejercicio 1.** ¿Se ejecuta de inmediato una orden limitada de compra a 50.05? Responde `True`
o `False`.
"""

# %%
se_ejecuta = None  # ← tu cálculo aquí

# %%
comprobar('s29.1', se_ejecuta)

# %% [solucion]
se_ejecuta = 50.05 >= asks_bc['precio'].min()

# %% [markdown]
"""
**Ejercicio 2.** Precio promedio de una compra a mercado de 3,000 acciones.
"""

# %%
precio_promedio = None  # ← tu cálculo aquí

# %%
comprobar('s29.2', precio_promedio, tol=1e-4)

# %% [solucion]
_, precio_promedio = ejecutar_mercado(asks_bc, 3_000)

# %% [markdown]
"""
**Ejercicio 3.** ¿Cuánto dinero extra se pagó frente a comprar las 3,000 al mejor ask (slippage
en $)?
"""

# %%
slippage = None  # ← tu cálculo aquí

# %%
comprobar('s29.3', slippage)

# %% [solucion]
slippage = (precio_promedio - 50.10) * 3_000

# %% [markdown]
"""
**Ejercicio 4.** ¿Cuál es el spread relativo (spread / precio medio) de BlueChip?
"""

# %%
spread_relativo = None  # ← tu cálculo aquí

# %%
comprobar('s29.4', spread_relativo)

# %% [solucion]
spread_relativo = (50.10 - 50.00) / ((50.10 + 50.00) / 2)
