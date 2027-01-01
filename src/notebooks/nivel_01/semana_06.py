# %% [markdown]
"""
# Semana 6 · Política monetaria y política fiscal

Temas: la regla de Taylor, la curva de rendimientos, el balance fiscal, la dinámica de la
deuda pública ($r$ frente a $g$) y el impacto de una subida de tasas en una empresa endeudada.
"""

# %% [markdown]
"""
## 1. ¿Cómo decide un banco central? La regla de Taylor

Una guía aproximada de la tasa de política:

$$i = r^* + \pi + 0.5(\pi - \pi^*) + 0.5\,\text{brecha del producto}$$

donde $r^*$ es la tasa real neutral y $\pi^*$ la meta de inflación.
"""

# %%
def taylor(inflacion, brecha, r_neutral=0.02, meta=0.03):
    return r_neutral + inflacion + 0.5 * (inflacion - meta) + 0.5 * brecha

escenarios = pd.DataFrame({
    'inflación': [0.03, 0.08, 0.02, 0.06],
    'brecha': [0.00, 0.01, -0.03, -0.02],
}, index=['En meta', 'Sobrecalentada', 'Recesión', 'Estanflación'])
escenarios['tasa sugerida'] = taylor(escenarios['inflación'], escenarios['brecha'])
escenarios.style.format('{:.2%}')

# %% [markdown]
"""
En la estanflación, la regla pide subir tasas por la inflación y bajarlas por la brecha
negativa: el dilema típico de un banco central.

## 2. La curva de rendimientos

Relaciona el rendimiento de los bonos con su plazo. Una curva **invertida** (cortos por encima
de largos) ha anticipado muchas recesiones: el mercado espera que el banco central baje tasas.
"""

# %%
plazos = np.array([0.25, 0.5, 1, 2, 3, 5, 7, 10, 20, 30])

def curva(nivel, pendiente, curvatura, tau=2.0):
    """Forma de Nelson-Siegel: nivel + pendiente·f1 + curvatura·f2."""
    x = plazos / tau
    f1 = (1 - np.exp(-x)) / x
    return nivel + pendiente * f1 + curvatura * (f1 - np.exp(-x))

curvas = pd.DataFrame({
    'Normal': curva(0.055, -0.025, 0.01),
    'Plana': curva(0.045, 0.0, 0.0),
    'Invertida': curva(0.040, 0.025, -0.005),
}, index=plazos)

fig, ax = plt.subplots()
for nombre in curvas:
    ax.plot(plazos, curvas[nombre] * 100, marker='o', label=nombre)
ax.set_title('Formas de la curva de rendimientos')
limpiar(ax, 'Plazo (años)', 'Rendimiento (%)')
plt.show()
print('Diferencial 10 años − 2 años (pb):')
print(((curvas.loc[10] - curvas.loc[2]) * 10_000).round(0))

# %% [markdown]
"""
## 3. El balance fiscal

* **Déficit total** = gasto − ingresos.
* **Déficit primario** = déficit total − intereses de la deuda.

Fiscalandia (sesión 3): $T = 80{,}000$, $G = 120{,}000$, PIB $= 500{,}000$ y deuda de
$300{,}000$ que paga 5 %.
"""

# %%
T, G, Y, D, r = 80_000, 120_000, 500_000, 300_000, 0.05
deficit = G - T
intereses = r * D
primario = deficit - intereses
print(f'Déficit total:    {deficit:,} ({pct(deficit / Y, 1)} del PIB)')
print(f'Intereses:        {intereses:,.0f} ({pct(intereses / Y, 1)} del PIB)')
print(f'Déficit primario: {primario:,.0f} ({pct(primario / Y, 1)} del PIB)')

# %% [markdown]
"""
## 4. La dinámica de la deuda: $r$ frente a $g$

$$\Delta\left(\frac{D}{Y}\right) \approx (r - g)\frac{D}{Y} - sp$$

donde $sp$ es el superávit primario. Simulamos 15 años con distintos crecimientos.
"""

# %%
def trayectoria(d0, r, g, sp, anios=15):
    d = [d0]
    for _ in range(anios):
        d.append(d[-1] * (1 + r) / (1 + g) - sp)
    return np.array(d)

fig, ax = plt.subplots()
for g in [0.02, 0.05, 0.07]:
    ax.plot(trayectoria(0.60, 0.05, g, sp=-0.05) * 100, label=f'g = {g:.0%}, déficit primario 5 %')
ax.plot(trayectoria(0.60, 0.05, 0.02, sp=0.018) * 100, '--', label='g = 2 %, superávit 1.8 % (estabiliza)')
ax.set_title('Deuda/PIB de Fiscalandia (r = 5 %)')
limpiar(ax, 'Años', 'Deuda / PIB (%)')
plt.show()

# %% [markdown]
"""
## 5. Una subida de tasas llega a la empresa

Una empresa con deuda a tasa variable de $50 M y EBIT de $12 M. El banco central sube la tasa
de 4 % a 9 % y, además, la recesión baja las ventas 18 %. La **cobertura de intereses**
(EBIT / intereses) es el indicador que vigilan los bancos en sus *covenants*.
"""

# %%
deuda, ebit = 50, 12
tabla = pd.DataFrame({
    'tasa': [0.04, 0.09, 0.09],
    'EBIT': [ebit, ebit, ebit * (1 - 0.18)],
}, index=['Antes', 'Sube la tasa', 'Sube la tasa + recesión'])
tabla['intereses'] = deuda * tabla['tasa']
tabla['cobertura'] = tabla['EBIT'] / tabla['intereses']
tabla['¿cumple covenant 2.0x?'] = tabla['cobertura'] >= 2.0
tabla.round(2)

# %% [markdown]
"""
## Ejercicios

MacroState (sesión 4): PIB de 2,400 millones, potencial de 2,000 millones y $PMgC = 0.8$.

**Ejercicio 1.** Calcula el multiplicador de los impuestos (con su signo).
"""

# %%
k_impuestos = None  # ← tu cálculo aquí

# %%
comprobar('s06.1', k_impuestos)

# %% [solucion]
k_impuestos = -0.8 / (1 - 0.8)

# %% [markdown]
"""
**Ejercicio 2.** ¿Cuánto deben subir los impuestos (en millones) para cerrar la brecha?
"""

# %%
delta_t = None  # ← tu cálculo aquí

# %%
comprobar('s06.2', delta_t)

# %% [solucion]
delta_t = (2_000 - 2_400) / k_impuestos

# %% [markdown]
"""
**Ejercicio 3.** Un país tiene deuda de 80 % del PIB, paga una tasa real de 6 % y crece 3 %
real. ¿Qué superávit primario (como proporción del PIB) estabiliza su deuda? Usa la
aproximación $sp = (r - g)\,D/Y$.
"""

# %%
sp_estable = None  # ← tu cálculo aquí

# %%
comprobar('s06.3', sp_estable)

# %% [solucion]
sp_estable = (0.06 - 0.03) * 0.80

# %% [markdown]
"""
**Ejercicio 4.** Con la regla de Taylor de este notebook ($r^* = 2\%$, meta de 3 %), ¿qué tasa
sugiere una inflación de 7 % con brecha del producto de +2 %?
"""

# %%
tasa_taylor = None  # ← tu cálculo aquí

# %%
comprobar('s06.4', tasa_taylor)

# %% [solucion]
tasa_taylor = taylor(0.07, 0.02)
