# %% [markdown]
"""
# Semana 3 · Teoría de la firma, costos y estructuras de mercado

Temas: costos fijos, variables, medios y marginales; la regla $IMg = CMg$; cuándo producir y
cuándo cerrar; monopolio frente a competencia y pérdida de eficiencia.
"""

# %% [markdown]
"""
## 1. Las curvas de costos

A partir del costo total $CT(Q) = CF + CV(Q)$ se derivan todas las demás:

| Curva | Fórmula |
|---|---|
| Costo medio | $CTMe = CT/Q$ |
| Costo variable medio | $CVMe = CV/Q$ |
| Costo marginal | $CMg = dCT/dQ$ |

Usamos la empresa de tabletas gráficas de la sesión 4: $CF = 5{,}000$ y $CV = 10Q + 0.01Q^2$.
"""

# %%
CF = 5_000

def cv(q):
    return 10 * q + 0.01 * q ** 2

def cmg(q):
    return 10 + 0.02 * q          # derivada de CT

q = np.arange(100, 3_001, 100)
costos = pd.DataFrame({'CF': CF, 'CV': cv(q), 'CT': CF + cv(q)}, index=pd.Index(q, name='Q'))
costos['CTMe'] = costos['CT'] / q
costos['CVMe'] = costos['CV'] / q
costos['CMg'] = cmg(q)
costos.iloc[::3].round(2)

# %%
fig, ax = plt.subplots()
ax.plot(q, costos['CTMe'], label='CTMe')
ax.plot(q, costos['CVMe'], label='CVMe')
ax.plot(q, costos['CMg'], label='CMg')
q_min = np.sqrt(CF / 0.01)       # mínimo del CTMe: CF/Q + 10 + 0.01Q
ax.scatter([q_min], [CF / q_min + 10 + 0.01 * q_min], color='black', zorder=3)
ax.set_ylim(0, 120)
ax.set_title('El CMg corta al CTMe en su mínimo')
limpiar(ax, 'Cantidad', '$ por unidad')
plt.show()
print(f'Mínimo del CTMe en Q = {q_min:.0f}: CTMe = CMg = {cmg(q_min):.2f}')

# %% [markdown]
"""
## 2. Maximizar beneficios en competencia perfecta

La empresa competitiva es *precio-aceptante*: su ingreso marginal es el precio. Produce
hasta que $P = CMg$. Comprobamos numéricamente que ese punto maximiza $\pi = PQ - CT$.
"""

# %%
P = 50
qs = np.arange(0, 4_001)
beneficio = P * qs - (CF + cv(qs))
q_opt = qs[beneficio.argmax()]
print(f'Óptimo numérico: Q = {q_opt}, beneficio = {dinero(beneficio.max(), 0)}')
print(f'Condición P = CMg: 50 = 10 + 0.02Q  ->  Q = {(P - 10) / 0.02:.0f}')

fig, ax = plt.subplots()
ax.plot(qs, beneficio)
ax.axvline(q_opt, color='gray', linestyle=':')
ax.axhline(0, color='black', linewidth=0.8)
ax.set_title('Beneficio según la cantidad producida')
limpiar(ax, 'Cantidad', 'Beneficio ($)', leyenda=False)
plt.show()

# %% [markdown]
"""
## 3. ¿Producir o cerrar?

* **Corto plazo:** produce si $P \ge \min CVMe$; el costo fijo se paga igual.
* **Largo plazo:** permanece sólo si $P \ge \min CTMe$.

El fabricante de zapatos de la sesión 3: $CF = 1{,}000$, costo variable de $5 por par, precio de $10.
"""

# %%
def decision(p, cvme_min, ctme_min):
    if p < cvme_min:
        return 'Cerrar ya'
    if p < ctme_min:
        return 'Producir en el corto plazo, salir en el largo'
    return 'Producir y permanecer'

for precio in [4, 8, 16]:
    print(f'P = {precio:>2}: {decision(precio, cvme_min=5, ctme_min=10 + 5)}')

cantidad = 100
perdida_si_produce = 10 * cantidad - (1_000 + 5 * cantidad)
print(f'\nCon 100 pares: producir pierde {dinero(-perdida_si_produce, 0)}; cerrar pierde {dinero(1_000, 0)}')

# %% [markdown]
"""
## 4. Monopolio frente a competencia

El monopolista enfrenta toda la demanda $P = a - bQ$. Su ingreso marginal tiene el doble de
pendiente, $IMg = a - 2bQ$, y produce donde $IMg = CMg$. Datos de la sesión 3: $P = 20 - 0.05Q$,
$CMg = 5$ y $CF = 1{,}000$.
"""

# %%
def monopolio(a, b, c, cf=0):
    q_m = (a - c) / (2 * b)
    p_m = a - b * q_m
    q_c = (a - c) / b
    return {
        'Q monopolio': q_m, 'P monopolio': p_m, 'Beneficio monopolio': (p_m - c) * q_m - cf,
        'Q competencia': q_c, 'P competencia': c,
        'DWL': 0.5 * (p_m - c) * (q_c - q_m),
    }

r = monopolio(20, 0.05, 5, cf=1_000)
display(pd.Series(r).round(2))

Q = np.linspace(0, 400, 200)
fig, ax = plt.subplots()
ax.plot(Q, 20 - 0.05 * Q, label='Demanda')
ax.plot(Q, 20 - 0.1 * Q, '--', label='Ingreso marginal')
ax.axhline(5, color='#2ca02c', label='CMg')
ax.fill([r['Q monopolio'], r['Q competencia'], r['Q monopolio']], [r['P monopolio'], 5, 5],
        color='#9467bd', alpha=0.3, label='Pérdida de eficiencia')
ax.set_ylim(0, 21)
ax.set_title('Monopolio: menos cantidad, mayor precio')
limpiar(ax, 'Cantidad', 'Precio')
plt.show()

# %% [markdown]
"""
## Ejercicios

Empresa de tabletas gráficas: $CF = 5{,}000$, $CV = 10Q + 0.01Q^2$, precio de mercado $50.

**Ejercicio 1.** ¿Qué cantidad maximiza el beneficio?
"""

# %%
q_tabletas = None  # ← tu cálculo aquí

# %%
comprobar('s03.1', q_tabletas)

# %% [solucion]
q_tabletas = (50 - 10) / 0.02

# %% [markdown]
"""
**Ejercicio 2.** Calcula el beneficio económico en esa cantidad.
"""

# %%
beneficio_tabletas = None  # ← tu cálculo aquí

# %%
comprobar('s03.2', beneficio_tabletas)

# %% [solucion]
beneficio_tabletas = 50 * 2_000 - (5_000 + cv(2_000))

# %% [markdown]
"""
**Ejercicio 3.** ¿Cuál es el precio mínimo al que la empresa produciría a largo plazo (el
mínimo del costo total medio)?
"""

# %%
precio_largo_plazo = None  # ← tu cálculo aquí

# %%
comprobar('s03.3', precio_largo_plazo)

# %% [solucion]
q_min = np.sqrt(5_000 / 0.01)                  # dCTMe/dQ = -CF/Q² + 0.01 = 0
precio_largo_plazo = 5_000 / q_min + 10 + 0.01 * q_min

# %% [markdown]
"""
**Ejercicio 4.** Un monopolista enfrenta $P = 30 - 0.1Q$ y tiene $CMg = 6$ constante. Responde
con `[cantidad, precio, pérdida de eficiencia]`.
"""

# %%
monopolista = None  # ← tu cálculo aquí

# %%
comprobar('s03.4', monopolista)

# %% [solucion]
r = monopolio(30, 0.1, 6)
monopolista = [r['Q monopolio'], r['P monopolio'], r['DWL']]
