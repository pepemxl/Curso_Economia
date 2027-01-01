# %% [markdown]
"""
# Semana 27 · Fusiones y adquisiciones (M&A) y valuación de startups

Temas: sinergias y prima de control, acreción o dilución del EPS, el método de capital de
riesgo (VC), valor pre-money y post-money, y la dilución de rondas futuras.
"""

# %% [markdown]
"""
## 1. ¿Cuánto vale una adquisición? Sinergias frente a prima

$$\text{Valor creado para el comprador} = VP(\text{sinergias}) - \text{Prima pagada} - \text{Costos de integración}$$

Muchas fusiones destruyen valor porque la prima pagada supera a las sinergias que realmente se
logran.
"""

# %%
def valor_para_comprador(valor_objetivo, prima, sinergia_anual, wacc, crecimiento, costos_integracion, logro=1.0):
    vp_sinergias = sinergia_anual * logro / (wacc - crecimiento)
    return vp_sinergias - prima * valor_objetivo - costos_integracion

logros = np.linspace(0, 1.2, 50)
fig, ax = plt.subplots()
for prima in [0.20, 0.35, 0.50]:
    ax.plot(logros * 100, [valor_para_comprador(1_000, prima, 40, 0.09, 0.02, 60, l) for l in logros],
            label=f'Prima {prima:.0%}')
ax.axhline(0, color='black', linewidth=0.8)
ax.set_title('Valor creado según el % de sinergias logradas')
limpiar(ax, 'Sinergias logradas (%)', 'Valor para el comprador')
plt.show()

# %% [markdown]
"""
## 2. Acreción o dilución del EPS

Si el comprador paga con acciones, el EPS combinado sube (acreción) cuando el P/E de la empresa
comprada es **menor** que el suyo, y baja (dilución) en caso contrario.
"""

# %%
def eps_combinado(un_comprador, acciones_comprador, precio_comprador, un_objetivo, precio_pagado, sinergias=0.0):
    nuevas_acciones = precio_pagado / precio_comprador
    return (un_comprador + un_objetivo + sinergias) / (acciones_comprador + nuevas_acciones)

eps_solo = 500 / 100
for pe_objetivo in [10, 15, 20, 30]:
    precio_pagado = 60 * pe_objetivo        # utilidad del objetivo = 60
    eps = eps_combinado(500, 100, 100, 60, precio_pagado)
    print(f'P/E del objetivo {pe_objetivo:>2} (comprador 20): EPS {eps_solo:.2f} -> {eps:.3f} '
          f'({"acreción" if eps > eps_solo else "dilución"} {eps / eps_solo - 1:+.1%})')

# %% [markdown]
"""
## 3. El método de capital de riesgo (VC)

1. Estimar el valor de salida (año $t$).
2. Descontarlo a la tasa objetivo del fondo (30–60 %): eso es el **post-money** de hoy.
3. **Pre-money** = post-money − inversión.
4. Participación exigida = inversión / post-money.
"""

# %%
def metodo_vc(inversion, valor_salida, tasa_objetivo, anios, retencion=1.0):
    post = valor_salida * retencion / (1 + tasa_objetivo) ** anios
    return pd.Series({'post-money': post, 'pre-money': post - inversion,
                      'participación': inversion / post})

metodo_vc(inversion=2_000_000, valor_salida=50_000_000, tasa_objetivo=0.50, anios=5)

# %% [markdown]
"""
### Sensibilidad: la tasa objetivo pesa muchísimo
"""

# %%
tasas = [0.30, 0.40, 0.50, 0.60]
salidas = [40e6, 60e6, 80e6, 100e6]
sens = pd.DataFrame([[metodo_vc(5e6, s, r, 4)['participación'] for s in salidas] for r in tasas],
                    index=pd.Index(tasas, name='tasa objetivo'),
                    columns=pd.Index([f'{s / 1e6:.0f} M' for s in salidas], name='valor de salida'))
sens.style.format('{:.1%}').background_gradient(cmap='Reds', axis=None)

# %% [markdown]
"""
## 4. La dilución que el método simple ignora

Antes de la salida, la startup hará más rondas que **diluyen** al fondo. Si se espera que el
fondo retenga sólo una fracción $R$ de su participación, debe exigir hoy:

$$\%_{hoy} = \frac{\%_{final}}{R}$$
"""

# %%
rondas = pd.DataFrame({'dilución de la ronda': [0.20, 0.15, 0.10]}, index=['Serie B', 'Serie C', 'Opciones a empleados'])
rondas['retención acumulada'] = (1 - rondas['dilución de la ronda']).cumprod()
retencion = rondas['retención acumulada'].iloc[-1]
print(rondas)
print(f'\nEl fondo conserva {retencion:.1%} de lo que compra hoy.')

# %% [markdown]
"""
## Ejercicios

MediTech (sesión 4): inversión de 5,000,000; tasa objetivo 40 %; salida en 4 años por
80,000,000.

**Ejercicio 1.** Calcula el valor post-money.
"""

# %%
post_money = None  # ← tu cálculo aquí

# %%
comprobar('s27.1', post_money)

# %% [solucion]
post_money = 80_000_000 / 1.40 ** 4

# %% [markdown]
"""
**Ejercicio 2.** Calcula el valor pre-money.
"""

# %%
pre_money = None  # ← tu cálculo aquí

# %%
comprobar('s27.2', pre_money)

# %% [solucion]
pre_money = post_money - 5_000_000

# %% [markdown]
"""
**Ejercicio 3.** ¿Qué participación debe exigir el fondo?
"""

# %%
participacion = None  # ← tu cálculo aquí

# %%
comprobar('s27.3', participacion)

# %% [solucion]
participacion = 5_000_000 / post_money

# %% [markdown]
"""
**Ejercicio 4.** Si se espera que las rondas futuras dejen al fondo con 70 % de lo que compra
hoy, ¿qué participación debe exigir ahora?
"""

# %%
participacion_diluida = None  # ← tu cálculo aquí

# %%
comprobar('s27.4', participacion_diluida)

# %% [solucion]
participacion_diluida = participacion / 0.70
