# %% [markdown]
"""
# Semana 2 · Teoría del consumidor y elasticidades

Temas: elección racional con restricción presupuestaria, elasticidad precio (punto y arco),
elasticidad ingreso y cruzada, ingreso total y el precio que maximiza el beneficio.
"""

# %% [markdown]
"""
## 1. La elección racional: utilidad y restricción presupuestaria

El consumidor elige la canasta que le da **más utilidad** sin gastar más de su ingreso $M$:

$$\max\; U(x, y) \quad \text{sujeto a} \quad p_x x + p_y y \le M$$

Con una utilidad Cobb-Douglas $U = x^{\alpha} y^{1-\alpha}$ el óptimo es gastar la fracción
$\alpha$ del ingreso en $x$: $x^* = \alpha M / p_x$. Lo comprobamos por fuerza bruta.
"""

# %%
def utilidad(x, y, alfa=0.4):
    return x ** alfa * y ** (1 - alfa)

M, px, py = 1_000, 20, 10

# Recorremos todas las canastas que agotan el presupuesto
x = np.linspace(0.01, M / px - 0.01, 2_000)
y = (M - px * x) / py
u = utilidad(x, y)
i = u.argmax()
print(f'Óptimo numérico:  x = {x[i]:.2f}, y = {y[i]:.2f}, U = {u[i]:.2f}')
print(f'Fórmula:          x = {0.4 * M / px:.2f}, y = {0.6 * M / py:.2f}')

# Curvas de indiferencia y recta presupuestaria
X, Y = np.meshgrid(np.linspace(1, 50, 200), np.linspace(1, 100, 200))
fig, ax = plt.subplots()
cs = ax.contour(X, Y, utilidad(X, Y), levels=[u[i] * 0.7, u[i], u[i] * 1.3], colors=['#aec7e8', '#1f77b4', '#aec7e8'])
ax.clabel(cs, fmt='U=%.0f')
ax.plot(x, y, color='#d62728', label='Restricción presupuestaria')
ax.scatter([x[i]], [y[i]], color='black', zorder=3, label='Canasta óptima')
ax.set_title('Elección del consumidor')
limpiar(ax, 'Bien x', 'Bien y')
plt.show()

# %% [markdown]
"""
En el óptimo, la curva de indiferencia es **tangente** a la recta presupuestaria: la tasa a la
que el consumidor quiere intercambiar los bienes ($TMS$) iguala la tasa a la que el mercado le
permite hacerlo ($p_x/p_y$).

## 2. Elasticidad precio de la demanda

$$E_p = \frac{\%\Delta Q}{\%\Delta P}$$

El cálculo simple depende de qué punto tomes como base. El **método del punto medio (arco)**
da el mismo resultado al subir o bajar el precio:

$$E_p^{arco} = \frac{(Q_2 - Q_1)/\bar Q}{(P_2 - P_1)/\bar P}$$
"""

# %%
def elasticidad_simple(p1, q1, p2, q2):
    return ((q2 - q1) / q1) / ((p2 - p1) / p1)

def elasticidad_arco(p1, q1, p2, q2):
    return ((q2 - q1) / ((q1 + q2) / 2)) / ((p2 - p1) / ((p1 + p2) / 2))

def clasificar(e):
    e = abs(e)
    return 'elástica' if e > 1 else 'inelástica' if e < 1 else 'unitaria'

# Refresco de la sesión 3: $2.00 -> $2.50, 100,000 -> 80,000 botellas
for nombre, f in [('Simple (sube)', lambda: elasticidad_simple(2, 100_000, 2.5, 80_000)),
                  ('Simple (baja)', lambda: elasticidad_simple(2.5, 80_000, 2, 100_000)),
                  ('Arco', lambda: elasticidad_arco(2, 100_000, 2.5, 80_000))]:
    e = f()
    print(f'{nombre:15s} Ep = {e:6.3f}  -> {clasificar(e)}')

# %% [markdown]
"""
## 3. Elasticidad e ingreso total

* Demanda **inelástica** ($|E_p| < 1$): subir el precio **aumenta** el ingreso.
* Demanda **elástica** ($|E_p| > 1$): subir el precio **reduce** el ingreso.
* El ingreso total es máximo donde $|E_p| = 1$.

Con una demanda lineal $Q = a - bP$ la elasticidad cambia a lo largo de la curva:
$E_p = -b\,P/Q$.
"""

# %%
a, b = 1_000, 5
P = np.linspace(1, 199, 199)
Q = a - b * P
tabla = pd.DataFrame({'Precio': P, 'Cantidad': Q, 'Ingreso': P * Q, 'Ep': -b * P / Q})

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))
ax1.plot(tabla['Precio'], tabla['Ingreso'])
ax1.axvline(a / (2 * b), color='gray', linestyle=':')
ax1.set_title('Ingreso total')
limpiar(ax1, 'Precio', 'Ingreso', leyenda=False)
ax2.plot(tabla['Precio'], tabla['Ep'].abs())
ax2.axhline(1, color='gray', linestyle=':')
ax2.set_ylim(0, 5)
ax2.set_title('|Ep| a lo largo de la demanda')
limpiar(ax2, 'Precio', '|Ep|', leyenda=False)
plt.show()

print(tabla.loc[tabla['Ingreso'].idxmax()].round(2))

# %% [markdown]
"""
## 4. Elasticidad ingreso y cruzada

| Elasticidad | Fórmula | Interpretación |
|---|---|---|
| Ingreso $E_i$ | $\%\Delta Q / \%\Delta M$ | $<0$ inferior, $0$–$1$ necesario, $>1$ lujo |
| Cruzada $E_c$ | $\%\Delta Q_x / \%\Delta P_y$ | $>0$ sustitutos, $<0$ complementarios |
"""

# %%
def tipo_por_ingreso(ei):
    if ei < 0:
        return 'inferior'
    return 'normal de lujo' if ei > 1 else 'normal necesario'

def relacion_cruzada(ec):
    return 'sustitutos' if ec > 0 else 'complementarios' if ec < 0 else 'independientes'

ejemplos = pd.DataFrame({
    'Bien': ['Transporte público', 'Arroz', 'Viajes al extranjero'],
    '%ΔQ': [-3, 2, 18],
    '%ΔIngreso': [10, 10, 10],
})
ejemplos['Ei'] = ejemplos['%ΔQ'] / ejemplos['%ΔIngreso']
ejemplos['Tipo'] = ejemplos['Ei'].map(tipo_por_ingreso)
ejemplos

# %% [markdown]
"""
## 5. El precio que maximiza el beneficio

Con costos variables, maximizar ingresos **no** es maximizar beneficios. La empresa de
refrescos tiene costo variable de $1.20 por botella y fijos de $50,000. Supongamos una demanda
lineal que pasa por los dos puntos observados ($2.00, 100,000) y ($2.50, 80,000).
"""

# %%
pendiente = (80_000 - 100_000) / (2.5 - 2.0)       # unidades por cada $1
intercepto = 100_000 - pendiente * 2.0
cv, cf = 1.20, 50_000

precios = np.linspace(1.2, 4.5, 331)
cantidades = np.maximum(intercepto + pendiente * precios, 0)
beneficio = (precios - cv) * cantidades - cf
p_opt = precios[beneficio.argmax()]
print(f'Demanda: Q = {intercepto:,.0f} {pendiente:+,.0f}·P')
print(f'Precio óptimo ≈ {dinero(p_opt)}; beneficio = {dinero(beneficio.max(), 0)}')

# Regla de Lerner: (P - CMg)/P = 1/|Ep| en el óptimo
ep_opt = pendiente * p_opt / (intercepto + pendiente * p_opt)
print(f'En el óptimo: margen de Lerner = {(p_opt - cv) / p_opt:.3f}, 1/|Ep| = {1 / abs(ep_opt):.3f}')

# %% [markdown]
"""
## Ejercicios

Datos de la sesión 4: el ingreso de los consumidores sube 10 % y la demanda de auriculares
inalámbricos sube 15 %. El precio de los auriculares con cable baja 8 % y la demanda de los
inalámbricos baja 4 %.

**Ejercicio 1.** Calcula la elasticidad ingreso de los auriculares inalámbricos.
"""

# %%
e_ingreso = None  # ← tu cálculo aquí

# %%
comprobar('s02.1', e_ingreso)

# %% [solucion]
e_ingreso = 0.15 / 0.10      # 1.5 > 1: bien normal de lujo

# %% [markdown]
"""
**Ejercicio 2.** Calcula la elasticidad cruzada y escribe en `relacion` si son
`'sustitutos'` o `'complementarios'`. Responde con la lista `[elasticidad, relacion]`.
"""

# %%
cruzada = None  # ← tu cálculo aquí: [ec, 'sustitutos' o 'complementarios']

# %%
comprobar('s02.2', cruzada)

# %% [solucion]
ec = -0.04 / -0.08
cruzada = [ec, relacion_cruzada(ec)]

# %% [markdown]
"""
**Ejercicio 3.** La bebida energética premium sube de $4.00 a $4.60 y sus ventas caen de
50,000 a 39,500 unidades. Calcula la elasticidad precio **por el método del arco**.
"""

# %%
ep_energetica = None  # ← tu cálculo aquí

# %%
comprobar('s02.3', ep_energetica)

# %% [solucion]
ep_energetica = elasticidad_arco(4.00, 50_000, 4.60, 39_500)

# %% [markdown]
"""
**Ejercicio 4.** Con $U = x^{0.3} y^{0.7}$, ingreso $M = 600$, $p_x = 15$ y $p_y = 7$, ¿cuántas
unidades del bien $x$ compra el consumidor? Puedes usar la fórmula o la fuerza bruta.
"""

# %%
x_optimo = None  # ← tu cálculo aquí

# %%
comprobar('s02.4', x_optimo)

# %% [solucion]
x_optimo = 0.3 * 600 / 15
