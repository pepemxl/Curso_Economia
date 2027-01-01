# %% [markdown]
"""
# Semana 11 · Valor del dinero en el tiempo: interés simple y compuesto

Temas: interés simple frente a compuesto, valor futuro y presente, despejar la tasa y el plazo,
tasa nominal frente a efectiva, capitalización continua y la regla del 72.
"""

# %% [markdown]
"""
## 1. Interés simple frente a compuesto

$$VF_{simple} = VP(1 + r\,n) \qquad VF_{compuesto} = VP(1 + r)^n$$

Con interés compuesto **los intereses generan intereses**. La diferencia es pequeña al
principio y enorme después.
"""

# %%
vp, r = 10_000, 0.08
anios = np.arange(0, 31)
simple = vp * (1 + r * anios)
compuesto = vp * (1 + r) ** anios

fig, ax = plt.subplots()
ax.plot(anios, simple, label='Interés simple')
ax.plot(anios, compuesto, label='Interés compuesto')
ax.fill_between(anios, simple, compuesto, alpha=0.15, color='#2ca02c', label='Interés sobre intereses')
ax.set_title('$10,000 al 8 % anual')
limpiar(ax, 'Años', 'Saldo ($)')
plt.show()

pd.DataFrame({'Simple': simple, 'Compuesto': compuesto, 'Diferencia': compuesto - simple},
             index=anios).loc[[1, 5, 10, 20, 30]].round(2)

# %% [markdown]
"""
## 2. Las cinco variables: VP, VF, r, n (y el pago, que veremos en la semana 13)

Con tres de ellas se despeja la cuarta:

$$VF = VP(1+r)^n \quad VP = \frac{VF}{(1+r)^n} \quad r = \left(\frac{VF}{VP}\right)^{1/n} - 1
\quad n = \frac{\ln(VF/VP)}{\ln(1+r)}$$
"""

# %%
def vf(vp, r, n):
    return vp * (1 + r) ** n

def vp_de(vf, r, n):
    return vf / (1 + r) ** n

def tasa(vp, vf, n):
    return (vf / vp) ** (1 / n) - 1

def plazo(vp, vf, r):
    return np.log(vf / vp) / np.log(1 + r)

print(f'VF de $1,000 al 10% en 5 años:        {dinero(vf(1_000, 0.10, 5))}')
print(f'VP de $1,610.51 a 5 años al 10%:      {dinero(vp_de(1_610.51, 0.10, 5))}')
print(f'Tasa que lleva $1,000 a $2,000 en 7a: {pct(tasa(1_000, 2_000, 7))}')
print(f'Años para duplicar al 6%:             {plazo(1, 2, 0.06):.2f}')

# %% [markdown]
"""
## 3. Tasa nominal frente a tasa efectiva

Una tasa nominal $j$ capitalizable $m$ veces al año equivale a una **tasa efectiva anual**:

$$EAR = \left(1 + \frac{j}{m}\right)^m - 1$$

Cuanto más frecuente la capitalización, más alta la EAR, con un límite: la capitalización
continua, $EAR = e^{j} - 1$.
"""

# %%
def ear(j, m):
    return (1 + j / m) ** m - 1

frecuencias = {'Anual': 1, 'Semestral': 2, 'Trimestral': 4, 'Mensual': 12, 'Diaria': 365}
tabla = pd.Series({k: ear(0.12, m) for k, m in frecuencias.items()})
tabla['Continua'] = np.exp(0.12) - 1
tabla.map(lambda x: pct(x, 4))

# %% [markdown]
"""
## 4. La regla del 72

Para estimar en cuántos años se duplica un capital: $n \approx 72 / (r \times 100)$. Veamos qué
tan buena es frente al cálculo exacto.
"""

# %%
tasas = np.array([0.01, 0.02, 0.04, 0.06, 0.08, 0.10, 0.15, 0.20, 0.30])
regla = pd.DataFrame({
    'Exacto': plazo(1, 2, tasas),
    'Regla del 72': 72 / (tasas * 100),
    'Regla del 69.3': 69.3 / (tasas * 100),
}, index=pd.Index(tasas, name='tasa'))
regla['Error regla 72'] = regla['Regla del 72'] / regla['Exacto'] - 1
regla.round(3)

# %% [markdown]
"""
La regla del 72 funciona mejor alrededor de 8 %; la del 69.3 ($\ln 2$) es exacta para
capitalización continua.

## 5. La trampa de la tasa promedio

Si una inversión gana +50 % un año y pierde −50 % el siguiente, el promedio aritmético es 0 %,
pero el dinero se redujo un 25 %. Lo correcto es la **media geométrica**:

$$\bar r_g = \left[\prod (1 + r_t)\right]^{1/n} - 1$$
"""

# %%
rendimientos = np.array([0.50, -0.50])
print('Promedio aritmético:', pct(rendimientos.mean()))
print('Media geométrica:   ', pct(np.prod(1 + rendimientos) ** (1 / len(rendimientos)) - 1))
print('Resultado de $100:  ', dinero(100 * np.prod(1 + rendimientos)))

# %% [markdown]
"""
## Ejercicios

**Ejercicio 1.** Inviertes $15,000 al 8 % anual compuesto. ¿Cuánto tienes en 10 años?
"""

# %%
vf_15000 = None  # ← tu cálculo aquí

# %%
comprobar('s11.1', vf_15000)

# %% [solucion]
vf_15000 = vf(15_000, 0.08, 10)

# %% [markdown]
"""
**Ejercicio 2.** Un pagaré paga $50,000 dentro de 5 años y tu tasa de descuento es 6 %. ¿Cuánto
pagarías hoy como máximo?
"""

# %%
vp_pagare = None  # ← tu cálculo aquí

# %%
comprobar('s11.2', vp_pagare)

# %% [solucion]
vp_pagare = vp_de(50_000, 0.06, 5)

# %% [markdown]
"""
**Ejercicio 3.** Banco A: 12 % capitalizable semestralmente. Banco B: 11.8 % capitalizable
mensualmente. Responde con `[EAR_A, EAR_B]`.
"""

# %%
ears = None  # ← tu cálculo aquí

# %%
comprobar('s11.3', ears)

# %% [solucion]
ears = [ear(0.12, 2), ear(0.118, 12)]

# %% [markdown]
"""
**Ejercicio 4.** ¿Cuántos años exactos tarda en duplicarse un capital al 9 % anual?
"""

# %%
anios_duplicar = None  # ← tu cálculo aquí

# %%
comprobar('s11.4', anios_duplicar)

# %% [solucion]
anios_duplicar = plazo(1, 2, 0.09)
