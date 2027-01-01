# %% [markdown]
"""
# Semana 25 · Presupuesto de capital: VAN, TIR y payback descontado

Temas: VAN, TIR, TIR modificada, payback simple y descontado, el conflicto VAN–TIR en proyectos
excluyentes (tasa de Fisher) y qué flujos sí cuentan (costos hundidos, costos de oportunidad).
"""

# %%
from scipy.optimize import brentq

def van(tasa, flujos):
    flujos = np.asarray(flujos, dtype=float)
    return (flujos / (1 + tasa) ** np.arange(len(flujos))).sum()

def tir(flujos):
    return brentq(lambda r: van(r, flujos), -0.99, 10)

# %% [markdown]
"""
## 1. Expansión de una planta

Calculamos los tres criterios a la vez y vemos el perfil del VAN.
"""

# %%
def payback(flujos, tasa=0.0):
    """Años (con fracción) hasta recuperar la inversión; tasa > 0 da el payback descontado."""
    flujos = np.asarray(flujos, dtype=float)
    descontados = flujos / (1 + tasa) ** np.arange(len(flujos))
    acumulado = descontados.cumsum()
    if acumulado[-1] < 0:
        return np.nan
    t = np.argmax(acumulado >= 0)
    return t - 1 + (-acumulado[t - 1]) / descontados[t]

planta = [-1_000_000, 250_000, 300_000, 350_000, 400_000, 300_000]
tasa = 0.10
tabla = pd.DataFrame({'flujo': planta, 'descontado': np.array(planta) / 1.10 ** np.arange(6)})
tabla['acumulado descontado'] = tabla['descontado'].cumsum()
display(tabla.round(0))
print(f'VAN = {dinero(van(tasa, planta), 0)}   TIR = {tir(planta):.2%}')
print(f'Payback simple = {payback(planta):.2f} años   Payback descontado = {payback(planta, tasa):.2f} años')

# %% [markdown]
"""
## 2. El conflicto VAN–TIR

Dos proyectos **mutuamente excluyentes**: A es grande y lento, B pequeño y rápido. La TIR
prefiere B, pero con tasas bajas el VAN prefiere A. Se cruzan en la **tasa de Fisher**: la TIR
del proyecto incremental (A − B).
"""

# %%
A = np.array([-10_000, 1_000, 2_000, 4_000, 6_000, 6_000])
B = np.array([-10_000, 6_000, 4_000, 2_500, 1_000, 500])
fisher = tir(A - B)

tasas = np.linspace(0, 0.30, 100)
fig, ax = plt.subplots()
ax.plot(tasas * 100, [van(r, A) for r in tasas], label=f'A (TIR {tir(A):.1%})')
ax.plot(tasas * 100, [van(r, B) for r in tasas], label=f'B (TIR {tir(B):.1%})')
ax.axvline(fisher * 100, color='gray', linestyle=':', label=f'Tasa de Fisher {fisher:.1%}')
ax.axhline(0, color='black', linewidth=0.8)
ax.set_title('Perfiles de VAN de dos proyectos excluyentes')
limpiar(ax, 'Tasa de descuento (%)', 'VAN ($)')
plt.show()

for r in [0.06, 0.15]:
    print(f'Con tasa {r:.0%}: VAN A = {van(r, A):,.0f}, VAN B = {van(r, B):,.0f} -> elegir {"A" if van(r, A) > van(r, B) else "B"}')

# %% [markdown]
"""
## 3. TIR modificada (TIRM)

La TIR supone que los flujos se reinvierten **a la propia TIR**. La TIRM los reinvierte a una
tasa realista (por ejemplo, el WACC):

$$TIRM = \left(\frac{VF(\text{flujos positivos, a la tasa de reinversión})}{VP(\text{flujos negativos})}\right)^{1/n} - 1$$
"""

# %%
def tirm(flujos, tasa_financiamiento, tasa_reinversion):
    flujos = np.asarray(flujos, dtype=float)
    n = len(flujos) - 1
    t = np.arange(len(flujos))
    vf_pos = (np.where(flujos > 0, flujos, 0) * (1 + tasa_reinversion) ** (n - t)).sum()
    vp_neg = -(np.where(flujos < 0, flujos, 0) / (1 + tasa_financiamiento) ** t).sum()
    return (vf_pos / vp_neg) ** (1 / n) - 1

for nombre, f in [('A', A), ('B', B)]:
    print(f'{nombre}: TIR {tir(f):.2%}  TIRM (10 %) {tirm(f, 0.10, 0.10):.2%}')

# %% [markdown]
"""
## 4. Los flujos que sí cuentan

Un análisis incremental sólo incluye lo que **cambia** por aceptar el proyecto:

* ❌ Costos hundidos (el estudio de mercado ya pagado).
* ✅ Costos de oportunidad (el terreno propio que se podría vender).
* ✅ Efectos sobre otros productos (canibalización).
* ✅ Capital de trabajo (sale al inicio, se recupera al final).
"""

# %%
anios = 5
flujo_operativo = np.array([0, 420, 460, 500, 520, 540], dtype=float)
flujos = pd.DataFrame({
    'Inversión en equipo': [-1_500] + [0] * anios,
    'Terreno (costo de oportunidad)': [-400] + [0] * (anios - 1) + [400],
    'Capital de trabajo': [-200] + [0] * (anios - 1) + [200],
    'Flujo operativo': flujo_operativo,
    'Canibalización': [0] + [-60] * anios,
})
flujos['Total'] = flujos.sum(axis=1)
print(f'Estudio de mercado ya pagado (300): NO se incluye.')
print(f'VAN correcto al 10 %: {van(0.10, flujos["Total"]):,.1f}')
print(f'VAN si se olvida el terreno y la canibalización: '
      f'{van(0.10, flujos["Total"] - flujos["Terreno (costo de oportunidad)"] - flujos["Canibalización"]):,.1f}')
flujos

# %% [markdown]
"""
## Ejercicios

CyberSec Corp (sesión 4): WACC 8 %; inversión −2,000,000; flujos de 500,000, 800,000,
1,200,000 y 1,000,000 en los años 1 a 4.

**Ejercicio 1.** Calcula el VAN.
"""

# %%
cybersec = [-2_000_000, 500_000, 800_000, 1_200_000, 1_000_000]

van_cybersec = None  # ← tu cálculo aquí

# %%
comprobar('s25.1', van_cybersec)

# %% [solucion]
van_cybersec = van(0.08, cybersec)

# %% [markdown]
"""
**Ejercicio 2.** Calcula la TIR.
"""

# %%
tir_cybersec = None  # ← tu cálculo aquí

# %%
comprobar('s25.2', tir_cybersec)

# %% [solucion]
tir_cybersec = tir(cybersec)

# %% [markdown]
"""
**Ejercicio 3.** Calcula el payback descontado (en años, con fracción).
"""

# %%
payback_cybersec = None  # ← tu cálculo aquí

# %%
comprobar('s25.3', payback_cybersec)

# %% [solucion]
payback_cybersec = payback(cybersec, 0.08)

# %% [markdown]
"""
**Ejercicio 4.** ¿A qué tasa de descuento son indiferentes los proyectos A y B de la sección 2?
"""

# %%
tasa_cruce = None  # ← tu cálculo aquí

# %%
comprobar('s25.4', tasa_cruce)

# %% [solucion]
tasa_cruce = tir(A - B)
