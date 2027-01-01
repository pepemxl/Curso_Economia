# %% [markdown]
"""
# Semana 7 · Ecuación contable, partida doble y ciclo contable

Temas: $A = P + E$, débitos y créditos, el libro diario como tabla, el libro mayor, balanza de
comprobación, devengo frente a caja y asientos de ajuste.
"""

# %% [markdown]
"""
## 1. El libro diario como una tabla

Cada asiento tiene al menos un débito y un crédito, y **la suma de débitos siempre es igual a la
de créditos**. Si guardamos cada línea en una tabla, el resto del ciclo contable se vuelve una
cuestión de agrupar y sumar.

Reglas de la partida doble:

| Tipo de cuenta | Aumenta con | Disminuye con |
|---|---|---|
| Activo, Gasto | Débito | Crédito |
| Pasivo, Patrimonio, Ingreso | Crédito | Débito |
"""

# %%
TIPOS = {
    'Efectivo': 'Activo', 'Cuentas por cobrar': 'Activo', 'Inventario': 'Activo',
    'Equipo de cómputo': 'Activo', 'Depreciación acumulada': 'Activo',
    'Cuentas por pagar': 'Pasivo', 'Capital social': 'Patrimonio',
    'Ingresos por ventas': 'Ingreso', 'Costo de ventas': 'Gasto',
    'Gasto de sueldos': 'Gasto', 'Gasto de depreciación': 'Gasto',
}

diario = []

def asiento(n, descripcion, *lineas):
    """lineas: (cuenta, debe, haber). Verifica que el asiento cuadre."""
    debe = sum(l[1] for l in lineas)
    haber = sum(l[2] for l in lineas)
    assert abs(debe - haber) < 1e-9, f'El asiento {n} no cuadra: {debe} ≠ {haber}'
    for cuenta, d, h in lineas:
        assert cuenta in TIPOS, f'Cuenta desconocida: {cuenta}'
        diario.append({'n': n, 'descripción': descripcion, 'cuenta': cuenta, 'debe': d, 'haber': h})

# TechRise S.A. (sesión 3)
asiento(1, 'Aporte de los socios', ('Efectivo', 10_000, 0), ('Capital social', 0, 10_000))
asiento(2, 'Compra de computadoras', ('Equipo de cómputo', 3_000, 0), ('Efectivo', 0, 3_000))
asiento(3, 'Licencias a crédito', ('Inventario', 2_000, 0), ('Cuentas por pagar', 0, 2_000))
asiento(4, 'Venta de licencias', ('Efectivo', 3_000, 0), ('Cuentas por cobrar', 2_000, 0),
        ('Ingresos por ventas', 0, 5_000))
asiento(4, 'Costo de lo vendido', ('Costo de ventas', 1_200, 0), ('Inventario', 0, 1_200))
asiento(5, 'Sueldos del mes', ('Gasto de sueldos', 800, 0), ('Efectivo', 0, 800))
asiento(6, 'Depreciación (ajuste)', ('Gasto de depreciación', 3_000 / 36, 0),
        ('Depreciación acumulada', 0, 3_000 / 36))

libro = pd.DataFrame(diario)
libro.round(2)

# %% [markdown]
"""
## 2. Libro mayor y balanza de comprobación

El **mayor** agrupa los movimientos por cuenta. El saldo natural depende del tipo de cuenta:
deudor para activos y gastos, acreedor para pasivos, patrimonio e ingresos.
"""

# %%
def balanza(libro):
    mayor = libro.groupby('cuenta')[['debe', 'haber']].sum()
    mayor['tipo'] = mayor.index.map(TIPOS)
    deudora = mayor['tipo'].isin(['Activo', 'Gasto'])
    mayor['saldo'] = np.where(deudora, mayor['debe'] - mayor['haber'], mayor['haber'] - mayor['debe'])
    return mayor.sort_values('tipo')

mayor = balanza(libro)
print('Total debe =', round(mayor['debe'].sum(), 2), '| Total haber =', round(mayor['haber'].sum(), 2))
mayor.round(2)

# %% [markdown]
"""
## 3. Cierre: del mayor a los estados financieros

Los ingresos y gastos forman el **Estado de Resultados**; su diferencia (la utilidad) pasa al
patrimonio. Con eso se comprueba la ecuación contable $A = P + E$.
"""

# %%
def estados(mayor):
    s = mayor.groupby('tipo')['saldo'].sum()
    utilidad = s.get('Ingreso', 0) - s.get('Gasto', 0)
    activos = s.get('Activo', 0)
    pasivos = s.get('Pasivo', 0)
    patrimonio = s.get('Patrimonio', 0) + utilidad
    return {'Utilidad neta': utilidad, 'Activos': activos, 'Pasivos': pasivos,
            'Patrimonio (con utilidad)': patrimonio, 'Cuadra': abs(activos - pasivos - patrimonio) < 1e-6}

pd.Series(estados(mayor))

# %% [markdown]
"""
Nota que la depreciación acumulada es un **contra-activo**: se registra en el haber de una
cuenta de activo, por eso su saldo aparece negativo y reduce el total de activos.

## 4. Devengo frente a caja

La utilidad del mes no es el efectivo que entró. Comparamos ambas medidas.
"""

# %%
cambio_efectivo = mayor.loc['Efectivo', 'saldo'] - 10_000      # sin contar el aporte inicial
print(f'Utilidad neta (devengo):              {dinero(estados(mayor)["Utilidad neta"])}')
print(f'Efectivo generado por la operación:  {dinero(3_000 - 800)}')
print(f'Cambio total de efectivo sin aporte: {dinero(cambio_efectivo)}')
print('\nLa diferencia: ventas a crédito (2,000), inventario comprado a crédito,')
print('depreciación que no es salida de caja y la compra de equipo (inversión).')

# %% [markdown]
"""
## Ejercicios

Panadería *Sweet Crumb* (sesión 4). Registra sus cuatro transacciones en un **diario nuevo**:

1. Los dueños aportan $20,000 en efectivo.
2. Compran hornos por $8,000: $3,000 en efectivo y el resto a crédito.
3. Compran harina y azúcar (inventario) por $2,000 en efectivo.
4. Pagan $1,000 de la deuda de los hornos en efectivo.

*Pista:* agrega `'Hornos': 'Activo'` a `TIPOS`, vacía `diario` con `diario.clear()` y reutiliza
`asiento`, `balanza` y `estados`.

**Ejercicio 1.** Responde con `[activos, pasivos, patrimonio]`.
"""

# %%
ecuacion = None  # ← tu cálculo aquí: [activos, pasivos, patrimonio]

# %%
comprobar('s07.1', ecuacion)

# %% [solucion]
TIPOS['Hornos'] = 'Activo'
diario.clear()
asiento(1, 'Aporte', ('Efectivo', 20_000, 0), ('Capital social', 0, 20_000))
asiento(2, 'Hornos', ('Hornos', 8_000, 0), ('Efectivo', 0, 3_000), ('Cuentas por pagar', 0, 5_000))
asiento(3, 'Insumos', ('Inventario', 2_000, 0), ('Efectivo', 0, 2_000))
asiento(4, 'Abono a la deuda', ('Cuentas por pagar', 1_000, 0), ('Efectivo', 0, 1_000))
e = estados(balanza(pd.DataFrame(diario)))
ecuacion = [e['Activos'], e['Pasivos'], e['Patrimonio (con utilidad)']]

# %% [markdown]
"""
**Ejercicio 2.** ¿Cuál es el saldo final de efectivo de Sweet Crumb?
"""

# %%
efectivo_final = None  # ← tu cálculo aquí

# %%
comprobar('s07.2', efectivo_final)

# %% [solucion]
efectivo_final = balanza(pd.DataFrame(diario)).loc['Efectivo', 'saldo']

# %% [markdown]
"""
**Ejercicio 3.** Los hornos tienen vida útil de 5 años y se deprecian en línea recta. ¿Cuál es
el gasto de depreciación **mensual**?
"""

# %%
depreciacion_mensual = None  # ← tu cálculo aquí

# %%
comprobar('s07.3', depreciacion_mensual)

# %% [solucion]
depreciacion_mensual = 8_000 / (5 * 12)
