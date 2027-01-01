# %% [markdown]
"""
# Semana 34 · Regulación bancaria: Basilea, liquidez y pruebas de estrés

Temas: activos ponderados por riesgo (RWA) y ratios de capital, razón de apalancamiento,
LCR con *haircuts*, NSFR y una prueba de estrés de capital y liquidez.
"""

# %% [markdown]
"""
## 1. Capital: activos ponderados por riesgo

No todos los activos son igual de riesgosos. Basilea (método estándar) los pondera:
"""

# %%
balance = pd.DataFrame({
    'saldo': [5_000, 20_000, 8_000, 30_000, 25_000, 12_000],
    'ponderador': [0.0, 0.0, 0.20, 0.35, 1.00, 1.50],
}, index=['Efectivo', 'Bonos soberanos', 'Interbancario (AA)', 'Hipotecas', 'Créditos a empresas', 'Créditos vencidos'])
balance['RWA'] = balance['saldo'] * balance['ponderador']
display(balance)

capital = pd.Series({'CET1': 6_500, 'AT1': 1_000, 'Tier 2': 1_500})
rwa = balance['RWA'].sum()
ratios = pd.Series({
    'CET1 / RWA': capital['CET1'] / rwa,
    'Tier 1 / RWA': (capital['CET1'] + capital['AT1']) / rwa,
    'Capital total / RWA': capital.sum() / rwa,
    'Apalancamiento (Tier 1 / activos)': (capital['CET1'] + capital['AT1']) / balance['saldo'].sum(),
})
minimos = pd.Series([0.07, 0.085, 0.105, 0.03], index=ratios.index)     # incluye colchón de conservación
pd.DataFrame({'ratio': ratios, 'mínimo': minimos, 'cumple': ratios >= minimos}).style.format(
    {'ratio': '{:.2%}', 'mínimo': '{:.2%}'})

# %% [markdown]
"""
## 2. Liquidez: el LCR

$$LCR = \frac{\text{Activos líquidos de alta calidad (HQLA)}}{\text{Salidas netas de efectivo en 30 días}} \ge 100\%$$

Cada activo cuenta con un **haircut** según su liquidez.
"""

# %%
def hqla(activos):
    return (activos['saldo'] * (1 - activos['haircut'])).sum()

activos_liquidos = pd.DataFrame({
    'saldo': [2_000, 3_000, 1_500, 10_000],
    'haircut': [0.0, 0.0, 0.50, 1.0],
}, index=['Efectivo y reservas', 'Soberanos AAA corto plazo', 'Corporativos AA', 'Hipotecas'])
activos_liquidos['cuenta como HQLA'] = activos_liquidos['saldo'] * (1 - activos_liquidos['haircut'])
display(activos_liquidos)

# Las salidas se estiman aplicando tasas de fuga a cada fuente de fondeo
fondeo = pd.DataFrame({
    'saldo': [20_000, 15_000, 8_000, 5_000],
    'tasa de salida': [0.05, 0.10, 0.25, 1.00],
}, index=['Depósitos minoristas estables', 'Depósitos minoristas menos estables',
          'Depósitos corporativos operativos', 'Fondeo mayorista sin garantía'])
salidas = (fondeo['saldo'] * fondeo['tasa de salida']).sum()
entradas = 1_500
salidas_netas = salidas - min(entradas, 0.75 * salidas)       # las entradas se topan al 75 %
print(f'HQLA = {hqla(activos_liquidos):,.0f}   Salidas netas = {salidas_netas:,.0f}   '
      f'LCR = {hqla(activos_liquidos) / salidas_netas:.1%}')

# %% [markdown]
"""
## 3. NSFR: fondeo estable a un año

$$NSFR = \frac{\text{Fondeo estable disponible (ASF)}}{\text{Fondeo estable requerido (RSF)}} \ge 100\%$$

Evita que el banco financie activos de largo plazo con dinero de muy corto plazo.
"""

# %%
asf = pd.DataFrame({'saldo': [9_000, 20_000, 15_000, 5_000, 10_000],
                    'factor': [1.0, 0.95, 0.90, 0.0, 0.50]},
                   index=['Capital', 'Minoristas estables', 'Minoristas menos estables', 'Mayorista < 6 meses', 'Bonos > 1 año'])
rsf = pd.DataFrame({'saldo': [5_000, 20_000, 30_000, 25_000],
                    'factor': [0.0, 0.05, 0.65, 0.85]},
                   index=['Efectivo', 'Soberanos', 'Hipotecas', 'Créditos a empresas'])
nsfr = (asf['saldo'] * asf['factor']).sum() / (rsf['saldo'] * rsf['factor']).sum()
print(f'NSFR = {nsfr:.1%}')

# %% [markdown]
"""
## 4. Una prueba de estrés

Escenario severo durante 3 años: suben los incumplimientos, cae el margen y hay retiro de
depósitos. ¿El banco mantiene su CET1 por encima del mínimo?
"""

# %%
def estres_capital(cet1, rwa, utilidad_base, perdidas_credito, crec_rwa):
    filas = []
    for anio, (perdida, crec) in enumerate(zip(perdidas_credito, crec_rwa), 1):
        cet1 = cet1 + utilidad_base - perdida
        rwa = rwa * (1 + crec)
        filas.append({'año': anio, 'pérdidas': perdida, 'CET1': cet1, 'RWA': rwa, 'ratio CET1': cet1 / rwa})
    return pd.DataFrame(filas).set_index('año')

base = estres_capital(6_500, rwa, 900, [300, 300, 300], [0.03, 0.03, 0.03])
severo = estres_capital(6_500, rwa, 400, [1_800, 1_400, 700], [0.08, 0.05, 0.02])

fig, ax = plt.subplots()
ax.plot([0, 1, 2, 3], [6_500 / rwa, *base['ratio CET1']], marker='o', label='Escenario base')
ax.plot([0, 1, 2, 3], [6_500 / rwa, *severo['ratio CET1']], marker='o', label='Escenario severo')
ax.axhline(0.07, color='#d62728', linestyle='--', label='Mínimo con colchón (7 %)')
ax.axhline(0.045, color='black', linestyle=':', label='Mínimo absoluto (4.5 %)')
ax.set_title('Ratio CET1 bajo estrés')
limpiar(ax, 'Año', 'CET1 / RWA')
plt.show()
severo.round(3)

# %% [markdown]
"""
## Ejercicios

GlobalBank (sesión 4): efectivo 2,000; soberanos AAA 3,000 (cuentan 100 %); corporativos AA
1,500 (cuentan 50 %); hipotecas 10,000 (no cuentan). Salidas netas a 30 días: 6,000.

**Ejercicio 1.** Calcula el HQLA.
"""

# %%
hqla_global = None  # ← tu cálculo aquí

# %%
comprobar('s34.1', hqla_global)

# %% [solucion]
hqla_global = 2_000 + 3_000 + 1_500 * 0.50

# %% [markdown]
"""
**Ejercicio 2.** Calcula el LCR (como proporción).
"""

# %%
lcr_global = None  # ← tu cálculo aquí

# %%
comprobar('s34.2', lcr_global)

# %% [solucion]
lcr_global = hqla_global / 6_000

# %% [markdown]
"""
**Ejercicio 3.** Si las salidas netas suben a 7,000, ¿cuál es el nuevo LCR?
"""

# %%
lcr_estres = None  # ← tu cálculo aquí

# %%
comprobar('s34.3', lcr_estres)

# %% [solucion]
lcr_estres = hqla_global / 7_000

# %% [markdown]
"""
**Ejercicio 4.** Un banco tiene CET1 de 4,200 y estos activos: 10,000 en soberanos (0 %),
40,000 en hipotecas (35 %) y 22,000 en créditos a empresas (100 %). ¿Cuál es su ratio CET1?
"""

# %%
cet1_ratio = None  # ← tu cálculo aquí

# %%
comprobar('s34.4', cet1_ratio)

# %% [solucion]
cet1_ratio = 4_200 / (10_000 * 0 + 40_000 * 0.35 + 22_000 * 1.0)
