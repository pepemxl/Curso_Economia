# %% [markdown]
"""
# Semana 1 · Oferta, demanda y equilibrio de mercado

Temas: costo de oportunidad, determinantes de la demanda y la oferta, equilibrio, excedentes
y escasez, movimientos vs. desplazamientos y el efecto de un impuesto.
"""

# %% [markdown]
"""
## 1. Costo de oportunidad y la frontera de posibilidades de producción

El costo de oportunidad de algo es **lo que sacrificas por obtenerlo**. La frontera de
posibilidades de producción (FPP) lo hace visible: un país que sólo produce computadoras y
trigo no puede tener más de ambos a la vez si ya usa todos sus recursos.
"""

# %%
# Una FPP cóncava: los recursos no son igual de buenos para ambos bienes.
computadoras = np.linspace(0, 100, 101)
trigo = 200 * np.sqrt(1 - (computadoras / 100) ** 2)

fig, ax = plt.subplots()
ax.plot(computadoras, trigo, label='FPP')
ax.scatter([60], [100], color='red', zorder=3, label='Ineficiente (dentro)')
ax.scatter([60], [160], color='green', zorder=3, label='Eficiente (sobre la FPP)')
ax.set_title('Frontera de posibilidades de producción')
limpiar(ax, 'Computadoras', 'Toneladas de trigo')
plt.show()

# Costo de oportunidad de pasar de 60 a 70 computadoras
t60 = np.interp(60, computadoras, trigo)
t70 = np.interp(70, computadoras, trigo)
print(f'Pasar de 60 a 70 computadoras cuesta {t60 - t70:.1f} toneladas de trigo '
      f'({(t60 - t70) / 10:.2f} por computadora)')

# %% [markdown]
"""
Observa que el costo de oportunidad **crece** conforme produces más computadoras: cada unidad
adicional exige mover recursos cada vez menos aptos para fabricarlas. Prueba con el tramo de
90 a 100.

## 2. Funciones de demanda y oferta

Con funciones lineales $Q_d = a - bP$ y $Q_s = c + dP$ es fácil ver la **ley de la demanda**
(pendiente negativa) y la **ley de la oferta** (pendiente positiva). Usamos el mercado de
*smartwatches* de la sesión 3: $Q_d = 1000 - 5P$, $Q_s = -200 + 10P$.
"""

# %%
def demanda(p, a=1000, b=5):
    return a - b * p

def oferta(p, c=-200, d=10):
    return np.maximum(c + d * p, 0)   # nadie ofrece cantidades negativas

precios = pd.Series([40, 60, 80, 100, 120], name='Precio')
tabla = pd.DataFrame({'Q demandada': demanda(precios), 'Q ofrecida': oferta(precios)}, index=precios)
tabla['Exceso de oferta'] = tabla['Q ofrecida'] - tabla['Q demandada']
tabla

# %% [markdown]
"""
Un exceso de oferta **positivo** es un excedente (sobran productos y el precio tiende a bajar);
uno **negativo** es escasez (faltan productos y el precio tiende a subir). Sólo en $P = 80$ el
mercado se vacía.

## 3. El equilibrio, algebraico y gráfico

Igualando $a - bP = c + dP$:

$$P^* = \frac{a - c}{b + d} \qquad Q^* = a - bP^*$$
"""

# %%
def equilibrio(a, b, c, d):
    p = (a - c) / (b + d)
    return p, a - b * p

p_eq, q_eq = equilibrio(1000, 5, -200, 10)
print(f'P* = {p_eq:.2f}   Q* = {q_eq:.2f}')

# Comprobación gratis: la oferta debe dar lo mismo
assert np.isclose(oferta(p_eq), q_eq)

# Gráfica con la convención de Marshall: precio en el eje vertical
p = np.linspace(20, 200, 200)
fig, ax = plt.subplots()
ax.plot(demanda(p), p, label='Demanda')
ax.plot(oferta(p), p, label='Oferta')
ax.scatter([q_eq], [p_eq], color='black', zorder=3)
ax.annotate(f'E ({q_eq:.0f}, {p_eq:.0f})', (q_eq, p_eq), xytext=(15, 10), textcoords='offset points')
ax.set_xlim(0, 1000)
ax.set_title('Mercado de smartwatches')
limpiar(ax, 'Cantidad', 'Precio')
plt.show()

# %% [markdown]
"""
## 4. Movimientos vs. desplazamientos

* Si cambia **el precio del propio bien**, nos movemos **sobre** la curva.
* Si cambia **otro determinante** (ingreso, precio de sustitutos, tecnología, expectativas...),
  **se desplaza** la curva completa.

Simulamos un aumento del ingreso que sube la demanda en 150 unidades a cualquier precio.
"""

# %%
p_1, q_1 = equilibrio(1000 + 150, 5, -200, 10)
print(f'Antes:   P* = {p_eq:.2f}, Q* = {q_eq:.2f}')
print(f'Después: P* = {p_1:.2f}, Q* = {q_1:.2f}')
print('La demanda se desplazó; la oferta NO: sólo nos movimos sobre ella.')

fig, ax = plt.subplots()
ax.plot(demanda(p), p, label='Demanda original')
ax.plot(demanda(p, a=1150), p, '--', label='Demanda con más ingreso')
ax.plot(oferta(p), p, label='Oferta')
ax.scatter([q_eq, q_1], [p_eq, p_1], color='black', zorder=3)
ax.set_xlim(0, 1100)
ax.set_title('Desplazamiento de la demanda')
limpiar(ax, 'Cantidad', 'Precio')
plt.show()

# %% [markdown]
"""
## 5. Un impuesto por unidad: incidencia y pérdida de eficiencia

Un impuesto $t$ que paga el productor desplaza la oferta **verticalmente** en $t$: ahora ofrece
según $P - t$. El precio al consumidor sube, el que recibe el productor baja, y las
transacciones que dejan de ocurrir generan la **pérdida de eficiencia** (DWL).
"""

# %%
def con_impuesto(t, a=1000, b=5, c=-200, d=10):
    p_cons, q = equilibrio(a, b, c - d * t, d)   # Qs = c + d(P - t)
    p_prod = p_cons - t
    p0, q0 = equilibrio(a, b, c, d)
    return {
        'P consumidor': p_cons,
        'P productor': p_prod,
        'Cantidad': q,
        'Recaudación': t * q,
        'DWL': 0.5 * t * (q0 - q),
        'Carga del consumidor': (p_cons - p0) / t,
    }

pd.Series(con_impuesto(15)).round(3)

# %%
# ¿Cómo crecen la recaudación y la DWL con el impuesto?
impuestos = np.arange(0, 121, 5)
efectos = pd.DataFrame([con_impuesto(t) for t in impuestos], index=impuestos)

fig, ax = plt.subplots()
ax.plot(impuestos, efectos['Recaudación'], label='Recaudación')
ax.plot(impuestos, efectos['DWL'], label='Pérdida de eficiencia')
ax.set_title('Curva de Laffer de un impuesto por unidad')
limpiar(ax, 'Impuesto por unidad ($)', '$')
plt.show()
print('Impuesto que maximiza la recaudación:', efectos['Recaudación'].idxmax())

# %% [markdown]
"""
La DWL crece con el **cuadrado** del impuesto, mientras que la recaudación primero sube y luego
baja: más allá de cierto punto, gravar más destruye tanto mercado que se recauda menos.

## Ejercicios

Usa el mercado de bicicletas eléctricas de la sesión 4: $Q_d = 200 - 2P$ y $Q_s = -40 + 4P$.

**Ejercicio 1.** Calcula el precio de equilibrio $P^*$.
"""

# %%
p_bici = None  # ← tu cálculo aquí

# %%
comprobar('s01.1', p_bici)

# %% [solucion]
p_bici, q_bici = equilibrio(200, 2, -40, 4)

# %% [markdown]
"""
**Ejercicio 2.** Si el precio se fija en $P = 50$, ¿cuál es el exceso de oferta
($Q_s - Q_d$)? Un número positivo es excedente; negativo, escasez.
"""

# %%
exceso_50 = None  # ← tu cálculo aquí

# %%
comprobar('s01.2', exceso_50)

# %% [solucion]
exceso_50 = (-40 + 4 * 50) - (200 - 2 * 50)

# %% [markdown]
"""
**Ejercicio 3.** El gobierno cobra a los productores un impuesto de $6 por bicicleta.
Calcula, en una lista `[precio al consumidor, precio al productor, cantidad, DWL]`, el nuevo
equilibrio y la pérdida de eficiencia.

*Pista:* puedes reutilizar `con_impuesto` cambiando sus parámetros.
"""

# %%
bici_impuesto = None  # ← tu cálculo aquí: [p_cons, p_prod, q, dwl]

# %%
comprobar('s01.3', bici_impuesto)

# %% [solucion]
r = con_impuesto(6, a=200, b=2, c=-40, d=4)
bici_impuesto = [r['P consumidor'], r['P productor'], r['Cantidad'], r['DWL']]

# %% [markdown]
"""
**Ejercicio 4.** Sube el precio de la gasolina y la demanda de bicicletas aumenta en 30
unidades a cualquier precio ($Q_d = 230 - 2P$). ¿Cuál es la nueva cantidad de equilibrio?
"""

# %%
q_gasolina = None  # ← tu cálculo aquí

# %%
comprobar('s01.4', q_gasolina)

# %% [solucion]
q_gasolina = equilibrio(230, 2, -40, 4)[1]
