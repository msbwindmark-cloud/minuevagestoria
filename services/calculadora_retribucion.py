"""
Calculadora de retribución en especie (IRPF).
Valora beneficios sociales para su inclusión en nómina y declaración.

Tipos soportados:
- Vehículo: 20% valor adquisición / valor mercado
- Seguro médico: prima satisfecha
- Vales comida: valor facial
- Vivienda: % valor catastral
- Préstamo: diferencia tipo mercado - tipo aplicado
- Plan de pensiones: aportación empleador
- Cheque guardería: importe
- Formación: coste
"""
from decimal import Decimal, ROUND_HALF_UP
from dataclasses import dataclass, field, asdict
from typing import Optional

# IRPF 2025 thresholds and rates
PORCENTAJE_VEHICULO = Decimal('0.20')
LIMITE_VEHICULO = Decimal('25000')
PORCENTAJE_VIVIENDA_CATASTRAL_REVISADO = Decimal('0.05')
PORCENTAJE_VIVIENDA_CATASTRAL_NO_REVISADO = Decimal('0.02')
PORCENTAJE_VIVIENDA_REFERENCIA = Decimal('0.10')
TIPO_REFERENCIA_MERCADO = Decimal('0.0425')  # Euribor + diferencial aprox
TOPE_VALES_COMIDA = Decimal('11.00')  # por día
LIMITE_EXENTO_SEGURO = Decimal('500.00')  # anual por persona
LIMITE_EXENTO_GUARDERIA = Decimal('1000.00')  # anual
MAX_EXENTO_RENDIMIENTOS = Decimal('0.30')  # 30% del rendimiento neto


TIPOS_DISPLAY = {
    'VEHICULO': 'Vehículo',
    'SEGURO_MEDICO': 'Seguro Médico',
    'VALES_COMIDA': 'Vales Comida',
    'VIVIENDA': 'Vivienda',
    'PRESTAMO': 'Préstamo',
    'PLAN_PENSIONES': 'Plan de Pensiones',
    'CHEQUE_GUARDERIA': 'Cheque Guardería',
    'FORMACION': 'Formación',
}


@dataclass
class CalculoRetribucion:
    tipo: str
    valor_bruto: Decimal
    valor_ingreso_cuenta: Decimal = Decimal('0')
    exento: Decimal = Decimal('0')
    exento_aplica: bool = False
    detalle: str = ''
    ingreso_cuenta_pct: Decimal = Decimal('0')

    @property
    def sujeto(self) -> Decimal:
        return (self.valor_bruto - self.exento).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    @property
    def tipo_display(self) -> str:
        return TIPOS_DISPLAY.get(self.tipo, self.tipo)


@dataclass
class ResultadoCalculo:
    total_bruto: Decimal = Decimal('0')
    total_exento: Decimal = Decimal('0')
    total_sujeto: Decimal = Decimal('0')
    total_ingreso_cuenta: Decimal = Decimal('0')
    calculos: list = field(default_factory=list)
    tipo_retencion_aplicado: Decimal = Decimal('0.20')


def calcular_vehiculo(valor_adquisicion: Decimal, uso_laboral_pct: Decimal = Decimal('100')) -> CalculoRetribucion:
    if uso_laboral_pct < 0 or uso_laboral_pct > 100:
        raise ValueError('uso_laboral_pct debe estar entre 0 y 100')
    valor = min(valor_adquisicion, LIMITE_VEHICULO)
    valoracion = valor * PORCENTAJE_VEHICULO
    valoracion *= (uso_laboral_pct / Decimal('100'))
    valoracion = valoracion.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    return CalculoRetribucion(
        tipo='VEHICULO',
        valor_bruto=valoracion,
        detalle=f'20% de {valor_adquisicion:g}€ (topado a {LIMITE_VEHICULO:g}€), uso laboral {uso_laboral_pct:g}%',
    )


def calcular_seguro_medico(prima_anual: Decimal, cubre_empleado: bool = True, cubre_familia: bool = False,
                           num_familiares: int = 0) -> CalculoRetribucion:
    exento = min(prima_anual, LIMITE_EXENTO_SEGURO + (LIMITE_EXENTO_SEGURO * Decimal(num_familiares) if cubre_familia else Decimal('0')))
    sujeto = max(prima_anual - exento, Decimal('0'))
    return CalculoRetribucion(
        tipo='SEGURO_MEDICO',
        valor_bruto=prima_anual,
        exento=exento,
        exento_aplica=True,
        detalle=f'Prima: {prima_anual:g}€, exento: {exento:g}€ (familiares: {num_familiares if cubre_familia else 0})',
    )


def calcular_vales_comida(num_dias: int, valor_diario: Decimal) -> CalculoRetribucion:
    valor_total = (Decimal(num_dias) * valor_diario).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    exento_total = (Decimal(num_dias) * min(valor_diario, TOPE_VALES_COMIDA)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    return CalculoRetribucion(
        tipo='VALES_COMIDA',
        valor_bruto=valor_total,
        exento=exento_total,
        exento_aplica=True,
        detalle=f'{num_dias} días × {valor_diario:g}€ (exento hasta {TOPE_VALES_COMIDA:g}€/día)',
    )


def calcular_vivienda(valor_catastral: Decimal, revisado: bool = False,
                      valor_referencia: Optional[Decimal] = None) -> CalculoRetribucion:
    pct = PORCENTAJE_VIVIENDA_CATASTRAL_REVISADO if revisado else PORCENTAJE_VIVIENDA_CATASTRAL_NO_REVISADO
    valoracion = (valor_catastral * pct).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    if valor_referencia is not None:
        por_referencia = (valor_referencia * PORCENTAJE_VIVIENDA_REFERENCIA).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        valoracion = max(valoracion, por_referencia)
    tipo_cat = 'revisado' if revisado else 'no revisado'
    detalle = f'{pct*100:g}% de {valor_catastral:g}€ catastro ({tipo_cat})'
    if valor_referencia is not None:
        detalle += f' / 10% referencia catastral {valor_referencia:g}€'
    return CalculoRetribucion(tipo='VIVIENDA', valor_bruto=valoracion, detalle=detalle)


def calcular_prestamo(capital: Decimal, interes_aplicado: Decimal, meses: int = 12) -> CalculoRetribucion:
    interes_mercado = TIPO_REFERENCIA_MERCADO
    if interes_aplicado >= interes_mercado:
        return CalculoRetribucion(
            tipo='PRESTAMO',
            valor_bruto=Decimal('0'),
            detalle=f'Interés {interes_aplicado*100:g}% ≥ mercado {interes_mercado*100:g}%, no hay retribución',
        )
    diferencia = interes_mercado - interes_aplicado
    # Interés anual simple sobre capital
    valoracion = (capital * diferencia * Decimal(meses) / Decimal('12')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    return CalculoRetribucion(
        tipo='PRESTAMO',
        valor_bruto=valoracion,
        detalle=f'Diferencia {diferencia*100:g}% × {capital:g}€ × {meses}m',
    )


def calcular_plan_pensiones(aportacion_empleador: Decimal, max_exento: Decimal = Decimal('8500')) -> CalculoRetribucion:
    exento = min(aportacion_empleador, max_exento)
    return CalculoRetribucion(
        tipo='PLAN_PENSIONES',
        valor_bruto=aportacion_empleador,
        exento=exento,
        exento_aplica=True,
        detalle=f'Aportación: {aportacion_empleador:g}€, exento: {exento:g}€ (máx. {max_exento:g}€)',
    )


def calcular_cheque_guarderia(importe_anual: Decimal) -> CalculoRetribucion:
    exento = min(importe_anual, LIMITE_EXENTO_GUARDERIA)
    return CalculoRetribucion(
        tipo='CHEQUE_GUARDERIA',
        valor_bruto=importe_anual,
        exento=exento,
        exento_aplica=True,
        detalle=f'Importe: {importe_anual:g}€, exento: {exento:g}€ (máx. {LIMITE_EXENTO_GUARDERIA:g}€)',
    )


def calcular_formacion(coste: Decimal, relacion_puesto: bool = True) -> CalculoRetribucion:
    if relacion_puesto:
        return CalculoRetribucion(
            tipo='FORMACION',
            valor_bruto=Decimal('0'),
            exento=Decimal('0'),
            exento_aplica=True,
            detalle=f'{coste:g}€ - Exento por relación con puesto de trabajo',
        )
    return CalculoRetribucion(
        tipo='FORMACION',
        valor_bruto=coste,
        detalle=f'{coste:g}€ - No relacionado con el puesto',
    )


def calcular_completo(calculos: list[CalculoRetribucion], tipo_retencion: Decimal = Decimal('0.20')) -> ResultadoCalculo:
    total_bruto = sum(c.valor_bruto for c in calculos)
    total_exento = sum(c.exento for c in calculos)
    resultado = ResultadoCalculo(
        total_bruto=total_bruto,
        total_exento=total_exento,
        total_sujeto=(total_bruto - total_exento).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
        calculos=calculos,
        tipo_retencion_aplicado=tipo_retencion,
    )
    resultado.total_ingreso_cuenta = (resultado.total_sujeto * tipo_retencion).quantize(
        Decimal('0.01'), rounding=ROUND_HALF_UP
    )
    for c in calculos:
        c.valor_ingreso_cuenta = (c.valor_bruto * tipo_retencion).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        c.ingreso_cuenta_pct = tipo_retencion
    return resultado
