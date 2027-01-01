# %% [markdown]
"""
# Semana 5 · Demanda y Oferta Agregada (DA-OA) y el multiplicador keynesiano

Temas: equilibrio macroeconómico, choques de demanda y de oferta, el multiplicador simple, el
multiplicador con impuestos e importaciones, y la elección del instrumento fiscal.
"""

# %% [markdown]
"""
## 1. El modelo DA-OA

Usamos versiones lineales: $Y_{DA} = a - bP$ (pendiente negativa) y una oferta agregada de
corto plazo $Y_{OA} = c + dP$. La oferta de largo plazo es vertical en el PIB potencial $Y_p$.
"""

# %%
def equilibrio_macro(a, b, c, d):
    p = (a - c) / (b + d)
    return p, a - b * p

Yp = 5_000
base = dict(a=8_000, b=30, c=2_000, d=30)
p0, y0 = equilibrio_macro(**base)
print(f'Equilibrio inicial: P = {p0:.1f}, Y = {y0:,.0f} (potencial {Yp:,})')

choques = {
    'Caída de la DA (−600)': dict(base, a=base['a'] - 600),
    'Choque de oferta negativo (−600)': dict(base, c=base['c'] - 600),
}
fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
P = np.linspace(60, 140, 100)
for ax, (nombre, params) in zip(axes, choques.items()):
    p1, y1 = equilibrio_macro(**params)
    ax.plot(base['a'] - base['b'] * P, P, label='DA')
    ax.plot(base['c'] + base['d'] * P, P, label='OA corto plazo')
    ax.plot(params['a'] - params['b'] * P, P, '--', color='#aec7e8')
    ax.plot(params['c'] + params['d'] * P, P, '--', color='#ff9896')
    ax.axvline(Yp, color='gray', linestyle=':', label='OA largo plazo')
    ax.scatter([y0, y1], [p0, p1], color='black', zorder=3)
    ax.set_title(f'{nombre}\nY: {y0:,.0f} → {y1:,.0f}   P: {p0:.0f} → {p1:.0f}')
    limpiar(ax, 'PIB real', 'Nivel de precios')
plt.show()

# %% [markdown]
"""
Una caída de la demanda baja **producción y precios**; un choque negativo de oferta baja la
producción pero **sube** los precios: es la *estanflación*, el escenario más difícil para la
política económica.

## 2. El multiplicador keynesiano

Cada peso de gasto nuevo se convierte en ingreso de alguien, que gasta una fracción $PMgC$ de
él, y así sucesivamente:

$$\Delta Y = \Delta G\,(1 + PMgC + PMgC^2 + \dots) = \frac{\Delta G}{1 - PMgC}$$
"""

# %%
def rondas_multiplicador(gasto, pmgc, n=15):
    rondas = gasto * pmgc ** np.arange(n)
    return pd.DataFrame({'gasto de la ronda': rondas, 'acumulado': rondas.cumsum()},
                        index=pd.RangeIndex(1, n + 1, name='ronda'))

r = rondas_multiplicador(500, 0.75)
print(f'Después de 15 rondas: {r["acumulado"].iloc[-1]:,.1f}; límite: {500 / (1 - 0.75):,.0f}')

fig, ax = plt.subplots()
ax.bar(r.index, r['gasto de la ronda'], label='Gasto de cada ronda')
ax.plot(r.index, r['acumulado'], marker='o', color='#d62728', label='Acumulado')
ax.axhline(2_000, color='gray', linestyle=':')
ax.set_title('Solaria: estímulo de $500 millones con PMgC = 0.75')
limpiar(ax, 'Ronda', 'Millones')
plt.show()

# %% [markdown]
"""
## 3. El multiplicador realista

Con impuestos ($t$) e importaciones ($m$) hay más **fugas** en cada ronda:

$$k = \frac{1}{1 - PMgC(1-t) + m}$$
"""

# %%
def multiplicador(pmgc, t=0.0, m=0.0):
    return 1 / (1 - pmgc * (1 - t) + m)

casos = pd.DataFrame([
    {'caso': 'Simple', 't': 0.0, 'm': 0.0},
    {'caso': 'Con impuestos', 't': 0.20, 'm': 0.0},
    {'caso': 'Con impuestos e importaciones', 't': 0.20, 'm': 0.12},
]).set_index('caso')
casos['k'] = [multiplicador(0.75, t, m) for t, m in zip(casos['t'], casos['m'])]
casos['ΔPIB por $500'] = casos['k'] * 500
casos.round(2)

# %% [markdown]
"""
## 4. ¿Gasto o recorte de impuestos?

Un recorte de impuestos se multiplica menos que el gasto: en la primera ronda sólo se gasta la
fracción $PMgC$ del dinero devuelto.

$$k_G = \frac{1}{1-PMgC} \qquad k_T = \frac{PMgC}{1-PMgC}$$
"""

# %%
pmgcs = np.linspace(0.5, 0.95, 50)
fig, ax = plt.subplots()
ax.plot(pmgcs, 1 / (1 - pmgcs), label='Gasto público (k_G)')
ax.plot(pmgcs, pmgcs / (1 - pmgcs), label='Recorte de impuestos (k_T)')
ax.set_yscale('log')
ax.set_title('Multiplicadores según la PMgC')
limpiar(ax, 'PMgC', 'Multiplicador (escala log)')
plt.show()

presupuesto = 400
for nombre, k in [('Gasto', 1 / 0.25), ('Recorte de impuestos', 0.75 / 0.25)]:
    print(f'{nombre:22s} k = {k:.1f}  ->  ΔPIB = {k * presupuesto:,.0f} millones')

# %% [markdown]
"""
## Ejercicios

Econolutia (sesión 4): PIB actual de 5,000 millones, potencial de 5,500 millones y $PMgC = 0.60$.

**Ejercicio 1.** Calcula el multiplicador simple.
"""

# %%
k_econolutia = None  # ← tu cálculo aquí

# %%
comprobar('s05.1', k_econolutia)

# %% [solucion]
k_econolutia = 1 / (1 - 0.60)

# %% [markdown]
"""
**Ejercicio 2.** ¿Cuánto debe aumentar el gasto público (en millones) para cerrar la brecha?
"""

# %%
delta_g = None  # ← tu cálculo aquí

# %%
comprobar('s05.2', delta_g)

# %% [solucion]
delta_g = (5_500 - 5_000) / k_econolutia

# %% [markdown]
"""
**Ejercicio 3.** Si Econolutia tuviera una tasa impositiva de 25 % y una propensión a importar
de 0.10, ¿cuál sería el multiplicador?
"""

# %%
k_realista = None  # ← tu cálculo aquí

# %%
comprobar('s05.3', k_realista)

# %% [solucion]
k_realista = multiplicador(0.60, t=0.25, m=0.10)

# %% [markdown]
"""
**Ejercicio 4.** Con el multiplicador simple, ¿de cuánto tendría que ser un **recorte de
impuestos** para cerrar la misma brecha de 500 millones?
"""

# %%
recorte = None  # ← tu cálculo aquí

# %%
comprobar('s05.4', recorte)

# %% [solucion]
k_t = 0.60 / (1 - 0.60)
recorte = 500 / k_t
