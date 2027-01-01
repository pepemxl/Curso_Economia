# %% [markdown]
"""
# Semana 9 · Estado de Flujos de Efectivo y Estado de Cambios en el Patrimonio

Temas: flujo de operación por el método indirecto, flujos de inversión y financiamiento, flujo
de caja libre, calidad del beneficio y el patrón de los tres flujos.
"""

# %% [markdown]
"""
## 1. El método indirecto

Parte de la utilidad neta y la "corrige" por todo lo que no fue efectivo:

* **Suma** gastos que no son salida de caja (depreciación, amortización).
* **Resta** aumentos de activos operativos (cuentas por cobrar, inventario).
* **Suma** aumentos de pasivos operativos (cuentas por pagar).
"""

# %%
def cfo_indirecto(utilidad, depreciacion, d_cxc, d_inventario, d_cxp):
    """Los d_* son variaciones del balance: positivo = aumentó."""
    partidas = pd.Series({
        'Utilidad neta': utilidad,
        '(+) Depreciación y amortización': depreciacion,
        '(−) Aumento en cuentas por cobrar': -d_cxc,
        '(−) Aumento en inventario': -d_inventario,
        '(+) Aumento en cuentas por pagar': d_cxp,
    })
    return partidas, partidas.sum()

partidas, cfo = cfo_indirecto(200, 50, d_cxc=30, d_inventario=20, d_cxp=40)   # sesión 3
display(partidas.to_frame('Monto'))
cfi = -80          # compra de maquinaria
cff = -50          # pago de préstamo
print(f'CFO = {cfo}, CFI = {cfi}, CFF = {cff}')
print(f'Variación neta de efectivo = {cfo + cfi + cff}')
print(f'Flujo de caja libre (CFO − CapEx) = {cfo - 80}')

# %% [markdown]
"""
## 2. Misma utilidad, destinos opuestos

SólidaCorp y FrágilCorp reportan una utilidad de $200. La diferencia está en el capital de
trabajo: FrágilCorp vende pero no cobra, y produce más de lo que vende.
"""

# %%
empresas = pd.DataFrame({
    'SólidaCorp': dict(utilidad=200, depreciacion=50, d_cxc=20, d_inventario=10, d_cxp=30, capex=80),
    'FrágilCorp': dict(utilidad=200, depreciacion=50, d_cxc=180, d_inventario=120, d_cxp=20, capex=80),
}).T

empresas['CFO'] = [cfo_indirecto(*fila[:5])[1] for fila in empresas.values]
empresas['FCF'] = empresas['CFO'] - empresas['capex']
empresas['Calidad (CFO/UN)'] = empresas['CFO'] / empresas['utilidad']
empresas['CapEx/Depreciación'] = empresas['capex'] / empresas['depreciacion']
empresas.round(2)

# %%
fig, ax = plt.subplots()
empresas[['utilidad', 'CFO', 'FCF']].plot.bar(ax=ax, rot=0)
ax.axhline(0, color='black', linewidth=0.8)
ax.set_title('La utilidad no es efectivo')
limpiar(ax, None, '$')
plt.show()

# %% [markdown]
"""
## 3. El patrón de los tres flujos

El signo de CFO, CFI y CFF cuenta la historia de la empresa:
"""

# %%
def diagnostico(cfo, cfi, cff):
    patrones = {
        ('+', '−', '−'): 'Madura y sana: financia su inversión y además paga deuda o dividendos',
        ('+', '−', '+'): 'En expansión: invierte más de lo que genera y pide financiamiento',
        ('−', '−', '+'): 'Startup o en problemas: quema caja y depende de financiamiento',
        ('+', '+', '−'): 'Reestructuración: vende activos para pagar deuda',
        ('−', '+', '+'): 'Alarma: vende activos y pide prestado para cubrir la operación',
    }
    clave = tuple('+' if x >= 0 else '−' for x in (cfo, cfi, cff))
    return clave, patrones.get(clave, 'Patrón poco común: revisar a detalle')

for caso in [(240, -80, -50), (300, -500, 250), (-120, -60, 200), (-50, 80, 30)]:
    print(caso, '->', *diagnostico(*caso))

# %% [markdown]
"""
## 4. El Estado de Cambios en el Patrimonio

Explica cómo pasa el patrimonio del inicio al final del año.
"""

# %%
cambios = pd.DataFrame({
    'Capital social': [1_000, 200, 0, 0],
    'Ganancias retenidas': [600, 0, 350, -120],
}, index=['Saldo inicial', 'Emisión de acciones', 'Utilidad neta', 'Dividendos'])
cambios.loc['Saldo final'] = cambios.sum()
cambios['Total'] = cambios.sum(axis=1)
cambios

# %% [markdown]
"""
## Ejercicios

GreenLeaf S.A. 2024 (sesión 4, millones): utilidad neta 500; depreciación 120; **disminución**
de cuentas por cobrar 50; aumento de inventario 80; aumento de cuentas por pagar 40; CapEx 200;
dividendos pagados 100; emisión de bonos 150.

**Ejercicio 1.** Calcula el CFO por el método indirecto.
"""

# %%
cfo_greenleaf = None  # ← tu cálculo aquí

# %%
comprobar('s09.1', cfo_greenleaf)

# %% [solucion]
_, cfo_greenleaf = cfo_indirecto(500, 120, d_cxc=-50, d_inventario=80, d_cxp=40)

# %% [markdown]
"""
**Ejercicio 2.** Responde con `[CFI, CFF]` (con su signo).
"""

# %%
cfi_cff = None  # ← tu cálculo aquí

# %%
comprobar('s09.2', cfi_cff)

# %% [solucion]
cfi_cff = [-200, -100 + 150]

# %% [markdown]
"""
**Ejercicio 3.** Calcula el flujo de caja libre de GreenLeaf.
"""

# %%
fcf_greenleaf = None  # ← tu cálculo aquí

# %%
comprobar('s09.3', fcf_greenleaf)

# %% [solucion]
fcf_greenleaf = cfo_greenleaf - 200

# %% [markdown]
"""
**Ejercicio 4.** Calcula la calidad del beneficio (CFO / utilidad neta) de GreenLeaf.
"""

# %%
calidad_greenleaf = None  # ← tu cálculo aquí

# %%
comprobar('s09.4', calidad_greenleaf)

# %% [solucion]
calidad_greenleaf = cfo_greenleaf / 500
