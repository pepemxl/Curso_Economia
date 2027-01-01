# %% [markdown]
"""
# Semana 19 · Validación de datos, tablas dinámicas, control de errores y escenarios

Temas: validar entradas antes de que rompan el modelo, el equivalente de SI.ERROR, tablas
dinámicas con `pivot_table`, el *switch* de escenarios (ELEGIR) y tablas de sensibilidad de
dos variables.
"""

# %% [markdown]
"""
## 1. Un conjunto de datos de ventas (con errores a propósito)
"""

# %%
rng = np.random.default_rng(19)
n = 400
ventas = pd.DataFrame({
    'fecha': pd.to_datetime('2024-01-01') + pd.to_timedelta(rng.integers(0, 365, n), unit='D'),
    'region': rng.choice(['Norte', 'Centro', 'Sur'], n, p=[0.3, 0.45, 0.25]),
    'producto': rng.choice(['Básico', 'Plus', 'Premium'], n, p=[0.5, 0.3, 0.2]),
    'unidades': rng.integers(1, 40, n),
    'precio': rng.choice([120.0, 250.0, 480.0], n),
})
# Errores típicos de captura
ventas.loc[[5, 77, 140], 'unidades'] = [-3, 0, 2_500]
ventas.loc[[12, 300], 'precio'] = [np.nan, -250.0]
ventas.loc[[45], 'region'] = ['norte ']
ventas.head()

# %% [markdown]
"""
## 2. Validación de datos

En Excel, *Validación de datos* impide capturar valores fuera de rango. En Python escribimos
las reglas explícitamente y marcamos cada fila que no las cumple.
"""

# %%
reglas = {
    'unidades fuera de 1–500': ~ventas['unidades'].between(1, 500),
    'precio faltante o ≤ 0': ~(ventas['precio'] > 0),
    'región no válida': ~ventas['region'].isin(['Norte', 'Centro', 'Sur']),
}
errores = pd.DataFrame(reglas)
print(errores.sum())
print(f'\nFilas con al menos un error: {errores.any(axis=1).sum()}')
ventas[errores.any(axis=1)]

# %%
# Corregir lo que se puede corregir y descartar el resto
limpias = ventas.copy()
limpias['region'] = limpias['region'].str.strip().str.capitalize()
validas = limpias['unidades'].between(1, 500) & (limpias['precio'] > 0)
limpias = limpias[validas].copy()
limpias['importe'] = limpias['unidades'] * limpias['precio']
print(f'{len(ventas)} filas -> {len(limpias)} válidas')

# %% [markdown]
"""
## 3. SI.ERROR: control de errores

`=SI.ERROR(A1/B1; 0)` oculta **cualquier** error, incluso los que deberías ver. En Python se
captura sólo el error esperado y se deja pasar el resto.
"""

# %%
def margen(utilidad, ventas):
    try:
        return utilidad / ventas
    except ZeroDivisionError:
        return np.nan      # sin ventas no hay margen: lo dejamos vacío, no en 0

for u, v in [(50, 400), (10, 0)]:
    print(f'margen({u}, {v}) = {margen(u, v)}')

# Con pandas, la división entre cero da inf: se limpia explícitamente
s = pd.Series([50, 10, 30]) / pd.Series([400, 0, 120])
print(s.replace([np.inf, -np.inf], np.nan))

# %% [markdown]
"""
## 4. Tablas dinámicas

`pivot_table` es la tabla dinámica de Excel: filas, columnas, valores y función de agregación.
"""

# %%
limpias['trimestre'] = limpias['fecha'].dt.to_period('Q').astype(str)
pivote = pd.pivot_table(limpias, index='region', columns='producto', values='importe',
                        aggfunc='sum', margins=True, margins_name='Total')
pivote.round(0)

# %%
trimestral = pd.pivot_table(limpias, index='trimestre', columns='region', values='importe', aggfunc='sum')
fig, ax = plt.subplots()
trimestral.plot.bar(ax=ax, rot=0)
ax.set_title('Ventas por trimestre y región')
limpiar(ax, 'Trimestre', 'Importe ($)')
plt.show()

# %% [markdown]
"""
## 5. El switch de escenarios

En Excel: una celda con 1, 2 o 3 y `=ELEGIR(A1; base; optimista; pesimista)`. En Python, un
diccionario de escenarios.
"""

# %%
escenarios = {
    'Base': {'inflacion': 0.03, 'crecimiento': 0.05, 'margen': 0.18},
    'Optimista': {'inflacion': 0.01, 'crecimiento': 0.09, 'margen': 0.22},
    'Pesimista': {'inflacion': 0.08, 'crecimiento': -0.02, 'margen': 0.12},
}

def utilidad_proyectada(escenario, ventas_base=10_000):
    e = escenarios[escenario]
    return ventas_base * (1 + e['crecimiento']) * e['margen']

pd.Series({nombre: utilidad_proyectada(nombre) for nombre in escenarios}).round(2)

# %% [markdown]
"""
## 6. Tabla de sensibilidad de dos variables

El equivalente a *Análisis Y si → Tabla de datos* con dos entradas: el VPN de un proyecto según
la tasa de descuento y el crecimiento de sus flujos.
"""

# %%
def vpn_proyecto(tasa, crecimiento, inversion=1_000, flujo1=150, anios=10):
    t = np.arange(1, anios + 1)
    flujos = flujo1 * (1 + crecimiento) ** (t - 1)
    return -inversion + (flujos / (1 + tasa) ** t).sum()

tasas = [0.08, 0.10, 0.12, 0.14]
crecimientos = [0.00, 0.02, 0.04, 0.06]
sensibilidad = pd.DataFrame([[vpn_proyecto(r, g) for g in crecimientos] for r in tasas],
                            index=pd.Index(tasas, name='tasa'), columns=pd.Index(crecimientos, name='crecimiento'))
sensibilidad.style.format('{:,.0f}').background_gradient(cmap='RdYlGn', axis=None)

# %% [markdown]
"""
## Ejercicios

**Ejercicio 1.** Dashboard de la sesión 4: inflación Base 3 %, Optimista 1 %, Pesimista 8 %. Con
el escenario **3** elegido, ¿cuál es el valor futuro de $1,000 a un año?
"""

# %%
inflaciones = [0.03, 0.01, 0.08]

vf_escenario_3 = None  # ← tu cálculo aquí

# %%
comprobar('s19.1', vf_escenario_3)

# %% [solucion]
eleccion = 3
vf_escenario_3 = 1_000 * (1 + inflaciones[eleccion - 1])     # ELEGIR es base 1

# %% [markdown]
"""
**Ejercicio 2.** En los datos **originales** (`ventas`), ¿cuántas filas tienen unidades fuera
del rango 1–500?
"""

# %%
filas_unidades_malas = None  # ← tu cálculo aquí

# %%
comprobar('s19.2', filas_unidades_malas)

# %% [solucion]
filas_unidades_malas = int((~ventas['unidades'].between(1, 500)).sum())

# %% [markdown]
"""
**Ejercicio 3.** Con los datos limpios, ¿cuál es el importe total vendido en la región
**Centro** del producto **Premium**?
"""

# %%
centro_premium = None  # ← tu cálculo aquí

# %%
comprobar('s19.3', centro_premium)

# %% [solucion]
centro_premium = pivote.loc['Centro', 'Premium']

# %% [markdown]
"""
**Ejercicio 4.** Con `vpn_proyecto`, ¿cuál es el VPN con tasa de 11 % y crecimiento de 3 %?
"""

# %%
vpn_11_3 = None  # ← tu cálculo aquí

# %%
comprobar('s19.4', vpn_11_3)

# %% [solucion]
vpn_11_3 = vpn_proyecto(0.11, 0.03)
