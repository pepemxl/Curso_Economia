# %% [markdown]
"""
# Semana 20 · Análisis de sensibilidad y simulación Monte Carlo

Temas: sensibilidad de una variable a la vez y el gráfico de tornado, simulación Monte Carlo
de un VPN, elección de distribuciones, número de iteraciones y lectura de los resultados
(media, percentiles, probabilidad de pérdida).
"""

# %%
from scipy import stats

# %% [markdown]
"""
## 1. Un proyecto con varios supuestos inciertos
"""

# %%
base = {'precio': 50.0, 'unidades': 10_000, 'costo_unitario': 30.0, 'fijos': 80_000,
        'inversion': 300_000, 'tasa': 0.10, 'anios': 5, 'impuestos': 0.30}

def vpn(p):
    flujo = ((p['precio'] - p['costo_unitario']) * p['unidades'] - p['fijos']) * (1 - p['impuestos'])
    anualidad = (1 - (1 + p['tasa']) ** -p['anios']) / p['tasa']
    return -p['inversion'] + flujo * anualidad

print(f'VPN base: {dinero(vpn(base), 0)}')

# %% [markdown]
"""
## 2. Sensibilidad y gráfico de tornado

Movemos **una variable a la vez** ±20 % y vemos cuánto cambia el VPN. El tornado ordena las
variables de mayor a menor impacto: dice dónde vale la pena afinar el supuesto.
"""

# %%
variables = ['precio', 'unidades', 'costo_unitario', 'fijos', 'inversion', 'tasa']
filas = []
for v in variables:
    bajo = vpn(dict(base, **{v: base[v] * 0.8}))
    alto = vpn(dict(base, **{v: base[v] * 1.2}))
    filas.append({'variable': v, '−20 %': bajo, '+20 %': alto, 'rango': abs(alto - bajo)})
tornado = pd.DataFrame(filas).set_index('variable').sort_values('rango')

fig, ax = plt.subplots()
centro = vpn(base)
ax.barh(tornado.index, tornado['−20 %'] - centro, left=centro, color='#d62728', label='−20 %')
ax.barh(tornado.index, tornado['+20 %'] - centro, left=centro, color='#1f77b4', label='+20 %')
ax.axvline(centro, color='black', linewidth=0.8)
ax.set_title('Tornado: VPN ante cambios de ±20 %')
limpiar(ax, 'VPN ($)', None)
plt.show()
tornado.round(0)

# %% [markdown]
"""
## 3. Monte Carlo: todas las variables inciertas a la vez

En lugar de un escenario, generamos **miles** de combinaciones aleatorias, cada variable con
su propia distribución:

* Precio: normal (puede ir hacia arriba o abajo de forma simétrica).
* Unidades: triangular (pesimista, más probable, optimista).
* Costo unitario: lognormal (no puede ser negativo y tiene sesgo al alza).
"""

# %%
rng = np.random.default_rng(20)
N = 20_000
sim = pd.DataFrame({
    'precio': rng.normal(50, 5, N),
    'unidades': rng.triangular(7_000, 10_000, 12_000, N),
    'costo_unitario': rng.lognormal(np.log(30), 0.10, N),
})
p = dict(base)
p.update({k: sim[k].to_numpy() for k in sim})
sim['vpn'] = vpn(p)

resumen = pd.Series({
    'VPN medio': sim['vpn'].mean(),
    'Desviación': sim['vpn'].std(),
    'Percentil 5': sim['vpn'].quantile(0.05),
    'Mediana': sim['vpn'].median(),
    'Percentil 95': sim['vpn'].quantile(0.95),
    'P(VPN < 0)': (sim['vpn'] < 0).mean(),
})
display(resumen.round(3))

fig, ax = plt.subplots()
ax.hist(sim['vpn'], bins=60, color='#1f77b4', alpha=0.75)
ax.axvline(0, color='#d62728', linestyle='--', label='VPN = 0')
ax.axvline(vpn(base), color='black', linestyle=':', label='VPN del caso base')
ax.set_title('Distribución del VPN simulado')
limpiar(ax, 'VPN ($)', 'Frecuencia')
plt.show()

# %% [markdown]
"""
Nota que el VPN medio simulado **no es igual** al VPN del caso base: las unidades tienen una
distribución asimétrica (su media es 9,667, no 10,000). Promediar supuestos no es lo mismo que
promediar resultados.

## 4. ¿Cuántas iteraciones hacen falta?

El error de la media simulada cae con $1/\sqrt N$. Vemos cómo se estabiliza la estimación.
"""

# %%
acumulada = sim['vpn'].expanding().mean()
fig, ax = plt.subplots()
ax.plot(acumulada.index + 1, acumulada)
ax.set_xscale('log')
ax.set_title('Convergencia de la media del VPN')
limpiar(ax, 'Iteraciones (escala log)', 'VPN medio ($)', leyenda=False)
plt.show()
for n in [100, 1_000, 10_000]:
    ee = sim['vpn'][:n].std() / np.sqrt(n)
    print(f'N = {n:>6}: media {sim["vpn"][:n].mean():>12,.0f}  ± {1.96 * ee:,.0f} (IC 95 %)')

# %% [markdown]
"""
## Ejercicios

Proyecto inmobiliario (sesión 4): inversión −2,000,000 hoy; en el año 1 se vende a un precio
Normal(2,500,000; 300,000) con costos Normal(300,000; 50,000) independientes; tasa 8 %.

**Ejercicio 1.** Calcula el VPN **esperado** de forma exacta (sin simular).
"""

# %%
vpn_esperado = None  # ← tu cálculo aquí

# %%
comprobar('s20.1', vpn_esperado)

# %% [solucion]
vpn_esperado = -2_000_000 + (2_500_000 - 300_000) / 1.08

# %% [markdown]
"""
**Ejercicio 2.** El flujo del año 1 (precio − costo) también es normal. Calcula de forma exacta
la probabilidad de que el VPN sea positivo.

*Pista:* la varianza de una diferencia de normales independientes es la suma de varianzas.
"""

# %%
p_exito = None  # ← tu cálculo aquí

# %%
comprobar('s20.2', p_exito)

# %% [solucion]
media_flujo = 2_500_000 - 300_000
desv_flujo = np.sqrt(300_000 ** 2 + 50_000 ** 2)
p_exito = 1 - stats.norm.cdf(2_000_000 * 1.08, media_flujo, desv_flujo)

# %% [markdown]
"""
**Ejercicio 3.** Ahora **simula** 100,000 iteraciones y estima la probabilidad de éxito. Se
acepta un margen de 2 %, porque cada simulación da un número un poco distinto.
"""

# %%
p_exito_simulada = None  # ← tu cálculo aquí

# %%
comprobar('s20.3', p_exito_simulada, tol=0.02)

# %% [solucion]
rng_ej = np.random.default_rng(2024)
precios = rng_ej.normal(2_500_000, 300_000, 100_000)
costos = rng_ej.normal(300_000, 50_000, 100_000)
vpns = -2_000_000 + (precios - costos) / 1.08
p_exito_simulada = (vpns > 0).mean()

# %% [markdown]
"""
**Ejercicio 4.** En el tornado de la sección 2, ¿qué variable tiene el **mayor** impacto en el
VPN? Responde con su nombre tal como aparece en la tabla (por ejemplo `'fijos'`).
"""

# %%
variable_clave = None  # ← tu cálculo aquí

# %%
comprobar('s20.4', variable_clave)

# %% [solucion]
variable_clave = tornado['rango'].idxmax()
