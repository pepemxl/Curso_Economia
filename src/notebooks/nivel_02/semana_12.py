# %% [markdown]
"""
# Semana 12 · Tasa nominal, efectiva, equivalencia de tasas e inflación

Temas: convertir cualquier tasa a cualquier periodicidad, la ecuación de Fisher (exacta y
aproximada), flujos nominales frente a reales y el efecto de los impuestos sobre el
rendimiento real.
"""

# %% [markdown]
"""
## 1. Una sola función para todas las conversiones

Dos tasas son **equivalentes** si producen la misma tasa efectiva anual. La estrategia es
siempre la misma: llevar todo a EAR y de ahí a la periodicidad que se pida.
"""

# %%
def a_efectiva(j, m):
    """Tasa nominal anual j con m capitalizaciones al año -> EAR."""
    return (1 + j / m) ** m - 1

def a_nominal(ear, m):
    """EAR -> tasa nominal anual con m capitalizaciones al año."""
    return m * ((1 + ear) ** (1 / m) - 1)

def tasa_periodo(ear, periodos_por_anio):
    """EAR -> tasa efectiva de un periodo (mensual = 12, trimestral = 4...)."""
    return (1 + ear) ** (1 / periodos_por_anio) - 1

e = a_efectiva(0.24, 12)
print(f'24 % nominal mensual -> EAR {pct(e, 4)}')
for m, nombre in [(1, 'anual'), (2, 'semestral'), (4, 'trimestral'), (52, 'semanal')]:
    print(f'  equivalente nominal capitalizable {nombre:10s}: {pct(a_nominal(e, m), 4)}')
print(f'Tasa efectiva mensual: {pct(tasa_periodo(e, 12), 4)}')

# %% [markdown]
"""
## 2. La ecuación de Fisher

$$1 + r_{nominal} = (1 + r_{real})(1 + \pi)$$

La aproximación $r_{real} \approx r_{nominal} - \pi$ funciona con tasas bajas, pero falla con
inflación alta.
"""

# %%
def real_exacta(nominal, inflacion):
    return (1 + nominal) / (1 + inflacion) - 1

casos = pd.DataFrame({'nominal': [0.05, 0.12, 0.40, 1.20], 'inflación': [0.03, 0.08, 0.30, 1.00]},
                     index=['Baja', 'Media', 'Alta', 'Hiperinflación'])
casos['real exacta'] = real_exacta(casos['nominal'], casos['inflación'])
casos['aproximación'] = casos['nominal'] - casos['inflación']
casos['error (pp)'] = (casos['aproximación'] - casos['real exacta']) * 100
casos.style.format({'nominal': '{:.1%}', 'inflación': '{:.1%}', 'real exacta': '{:.2%}',
                    'aproximación': '{:.2%}', 'error (pp)': '{:.2f}'})

# %% [markdown]
"""
## 3. Consistencia: flujos nominales con tasa nominal, reales con tasa real

Un proyecto genera 1,000 **reales** (a precios de hoy) durante 5 años. Inflación 6 %, tasa
real exigida 4 %. Si descontamos bien, ambos caminos dan el **mismo** valor presente.
"""

# %%
inflacion, r_real = 0.06, 0.04
r_nominal = (1 + r_real) * (1 + inflacion) - 1
t = np.arange(1, 6)
flujos_reales = np.full(5, 1_000.0)
flujos_nominales = flujos_reales * (1 + inflacion) ** t

vp_real = (flujos_reales / (1 + r_real) ** t).sum()
vp_nominal = (flujos_nominales / (1 + r_nominal) ** t).sum()
vp_mezclado = (flujos_reales / (1 + r_nominal) ** t).sum()      # ¡error típico!
print(f'Reales con tasa real:        {dinero(vp_real)}')
print(f'Nominales con tasa nominal:  {dinero(vp_nominal)}')
print(f'Reales con tasa nominal:     {dinero(vp_mezclado)}  <- subvalúa el proyecto')

# %% [markdown]
"""
## 4. Inflación + impuestos: el rendimiento real después de impuestos

Los impuestos se cobran sobre el rendimiento **nominal**, incluida la parte que sólo compensa la
inflación. Con inflación alta, un rendimiento real positivo antes de impuestos puede volverse
negativo.
"""

# %%
def real_despues_impuestos(nominal, inflacion, impuesto):
    return (1 + nominal * (1 - impuesto)) / (1 + inflacion) - 1

inflaciones = np.linspace(0, 0.15, 61)
fig, ax = plt.subplots()
for imp in [0.0, 0.20, 0.35]:
    ax.plot(inflaciones * 100, [real_despues_impuestos(i + 0.03, i, imp) * 100 for i in inflaciones],
            label=f'Impuesto {imp:.0%}')
ax.axhline(0, color='black', linewidth=0.8)
ax.set_title('Bono que paga inflación + 3 %: rendimiento real neto')
limpiar(ax, 'Inflación (%)', 'Rendimiento real después de impuestos (%)')
plt.show()

# %% [markdown]
"""
## Ejercicios

**Ejercicio 1.** Una tarjeta cobra 36 % nominal anual capitalizable mensualmente. ¿Cuál es su
tasa efectiva anual?
"""

# %%
ear_tarjeta = None  # ← tu cálculo aquí

# %%
comprobar('s12.1', ear_tarjeta)

# %% [solucion]
ear_tarjeta = a_efectiva(0.36, 12)

# %% [markdown]
"""
**Ejercicio 2.** La refinancian con una tasa **nominal semestral** capitalizable trimestralmente
(2 capitalizaciones por semestre). ¿Qué tasa semestral $j$ es equivalente? (Sesión 4.)

*Pista:* busca la tasa trimestral equivalente y multiplícala por 2.
"""

# %%
j_semestral = None  # ← tu cálculo aquí

# %%
comprobar('s12.2', j_semestral)

# %% [solucion]
j_semestral = 2 * tasa_periodo(ear_tarjeta, 4)

# %% [markdown]
"""
**Ejercicio 3.** Un certificado paga 15 % nominal capitalizable mensualmente y la inflación es
9 %. Calcula `[EAR, tasa real exacta]`.
"""

# %%
certificado = None  # ← tu cálculo aquí

# %%
comprobar('s12.3', certificado)

# %% [solucion]
ear_cert = a_efectiva(0.15, 12)
certificado = [ear_cert, real_exacta(ear_cert, 0.09)]

# %% [markdown]
"""
**Ejercicio 4.** Un depósito rinde 11 % nominal, la inflación es 7 % y los intereses pagan 30 % de
impuesto. ¿Cuál es el rendimiento real después de impuestos?
"""

# %%
real_neto = None  # ← tu cálculo aquí

# %%
comprobar('s12.4', real_neto)

# %% [solucion]
real_neto = real_despues_impuestos(0.11, 0.07, 0.30)
