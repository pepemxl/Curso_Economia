# %% [markdown]
"""
# Semana 18 · Modelo de tres estados financieros proyectados

Temas: supuestos (*drivers*), proyección del Estado de Resultados, calendario de activo fijo
(PP&E), capital de trabajo con días, flujo de efectivo y el efectivo como cuenta que cierra el
balance. Al final, el balance **debe cuadrar** en cada año.
"""

# %% [markdown]
"""
## 1. Los supuestos en un solo lugar

Igual que en Excel, todo lo que se puede cambiar va en un bloque de supuestos; el resto son
fórmulas. Así se puede auditar y hacer escenarios.
"""

# %%
supuestos = {
    'crecimiento_ventas': [0.10, 0.08, 0.07, 0.06, 0.05],
    'margen_ebitda': 0.20,
    'depreciacion_pct_ppe': 0.025,     # depreciación como % del PP&E inicial de cada año
    'capex_pct_ventas': 0.045,
    'tasa_interes': 0.05,
    'tasa_impuestos': 0.25,
    'dias_inventario': 73,             # sobre costo de ventas (ventas − EBITDA, simplificado)
    'dias_proveedores': 36.5,
    'payout': 0.0,                     # dividendos / utilidad neta
}

inicial = {'ventas': 1_000, 'efectivo': 100, 'inventario': 200, 'ppe': 800,
           'proveedores': 100, 'deuda': 600, 'patrimonio': 400}

# %% [markdown]
"""
## 2. El modelo

Cada año sigue el orden en que se construye en Excel:

1. Estado de Resultados (ventas → EBITDA → EBIT → utilidad neta).
2. Calendario de PP&E: $PPE_{t} = PPE_{t-1} + CapEx - Depreciación$.
3. Capital de trabajo con días: $Inventario = Costo \times días / 365$.
4. Flujo de efectivo: operación + inversión + financiamiento.
5. El efectivo del balance es el del año anterior más el flujo: **no es un dato**, por eso el
   balance cuadra solo si todo lo demás está bien.
"""

# %%
def modelo(s, ini, anios=5):
    filas = []
    prev = dict(ini)
    for t in range(anios):
        ventas = prev['ventas'] * (1 + s['crecimiento_ventas'][t])
        ebitda = ventas * s['margen_ebitda']
        dep = prev['ppe'] * s['depreciacion_pct_ppe']
        ebit = ebitda - dep
        intereses = prev['deuda'] * s['tasa_interes']
        ebt = ebit - intereses
        impuestos = max(ebt, 0) * s['tasa_impuestos']
        un = ebt - impuestos

        capex = ventas * s['capex_pct_ventas']
        ppe = prev['ppe'] + capex - dep
        costo = ventas - ebitda
        inventario = costo * s['dias_inventario'] / 365
        proveedores = costo * s['dias_proveedores'] / 365
        dividendos = un * s['payout']

        cfo = un + dep - (inventario - prev['inventario']) + (proveedores - prev['proveedores'])
        cfi = -capex
        cff = -dividendos
        efectivo = prev['efectivo'] + cfo + cfi + cff

        patrimonio = prev['patrimonio'] + un - dividendos
        activos = efectivo + inventario + ppe
        pasivo_patrimonio = proveedores + prev['deuda'] + patrimonio
        fila = dict(ventas=ventas, ebitda=ebitda, depreciacion=dep, ebit=ebit, intereses=intereses,
                    utilidad_neta=un, capex=capex, cfo=cfo, flujo_neto=cfo + cfi + cff,
                    efectivo=efectivo, inventario=inventario, ppe=ppe, activos=activos,
                    proveedores=proveedores, deuda=prev['deuda'], patrimonio=patrimonio,
                    descuadre=activos - pasivo_patrimonio)
        filas.append(fila)
        prev = fila
    return pd.DataFrame(filas, index=pd.Index(range(1, anios + 1), name='Año')).T

proyeccion = modelo(supuestos, inicial)
proyeccion.round(1)

# %%
assert np.allclose(proyeccion.loc['descuadre'], 0), 'El balance no cuadra'
print('✔ El balance cuadra en todos los años')

fig, ax = plt.subplots()
proyeccion.loc[['utilidad_neta', 'cfo', 'flujo_neto']].T.plot(ax=ax, marker='o')
ax.set_title('Utilidad, flujo operativo y flujo neto')
limpiar(ax, 'Año', '$')
plt.show()

# %% [markdown]
"""
## 3. Cambiar un supuesto y ver todo el efecto

Si el inventario rota más lento (120 días en lugar de 73), el modelo recalcula todo y el
balance sigue cuadrando: la caja absorbe la diferencia.
"""

# %%
lento = dict(supuestos, dias_inventario=120)
comparacion = pd.DataFrame({
    'Base': modelo(supuestos, inicial).loc['efectivo'],
    'Inventario a 120 días': modelo(lento, inicial).loc['efectivo'],
})
comparacion.round(1)

# %% [markdown]
"""
## Ejercicios

Empresa de logística (sesión 4), **un solo año**: ventas año 0 = 1,000; crecimiento 10 %;
margen EBITDA 20 %; depreciación 20; intereses 30; impuestos 25 %; CapEx 50. Balance inicial:
efectivo 100, inventario 200, PP&E 800, proveedores 100, deuda 600, ganancias retenidas 400.
Inventario y proveedores no cambian, no hay dividendos ni cambios de deuda.

**Ejercicio 1.** Calcula la utilidad neta del año 1.
"""

# %%
un_logistica = None  # ← tu cálculo aquí

# %%
comprobar('s18.1', un_logistica)

# %% [solucion]
ventas_1 = 1_000 * 1.10
ebit_1 = ventas_1 * 0.20 - 20
un_logistica = (ebit_1 - 30) * (1 - 0.25)

# %% [markdown]
"""
**Ejercicio 2.** ¿Cuál es el PP&E al cierre del año 1?
"""

# %%
ppe_1 = None  # ← tu cálculo aquí

# %%
comprobar('s18.2', ppe_1)

# %% [solucion]
ppe_1 = 800 + 50 - 20

# %% [markdown]
"""
**Ejercicio 3.** ¿Cuál es el efectivo al cierre del año 1 (el "plug")?
"""

# %%
efectivo_1 = None  # ← tu cálculo aquí

# %%
comprobar('s18.3', efectivo_1)

# %% [solucion]
efectivo_1 = 100 + un_logistica + 20 - 50

# %% [markdown]
"""
**Ejercicio 4.** Comprueba el balance: responde con `[total activos, total pasivo + patrimonio]`.
"""

# %%
balance_1 = None  # ← tu cálculo aquí

# %%
comprobar('s18.4', balance_1)

# %% [solucion]
balance_1 = [efectivo_1 + 200 + ppe_1, 100 + 600 + 400 + un_logistica]
