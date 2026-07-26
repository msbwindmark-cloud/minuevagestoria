"""
Generación de remesas SEPA (ISO 20022)
"""
from facturacion.models import CobroRecurrente, RemesaSEPA
from django.utils import timezone


def generar_xml_sepa(remesa):
    """
    Genera archivo XML SEPA Direct Debit (CORE)
    Formato ISO 20022 pain.008.001.02
    """
    from datetime import datetime

    cobros = remesa.cobros.filter(activo=True)

    lines = []
    lines.append('<?xml version="1.0" encoding="UTF-8"?>')
    lines.append('<Document xmlns="urn:iso:std:iso:20022:tech:xsd:pain.008.001.02">')
    lines.append('  <CstmrDrctDbtInitn>')
    lines.append(f'    <GrpHdr>')
    lines.append(f'      <MsgId>REMESA-{remesa.id}-{datetime.now().strftime("%Y%m%d%H%M%S")}</MsgId>')
    lines.append(f'      <CreDtTm>{datetime.now().isoformat()}</CreDtTm>')
    lines.append(f'      <NbOfTxs>{cobros.count()}</NbOfTxs>')
    lines.append(f'      <CtrlSum>{sum(c.importe for c in cobros):.2f}</CtrlSum>')
    lines.append(f'      <InitgPty><Nm>MINOTARIA GESTORIA</Nm></InitgPty>')
    lines.append(f'    </GrpHdr>')

    for cobro in cobros:
        lines.append(f'    <PmtInf>')
        lines.append(f'      <PmtMtd>DD</PmtMtd>')
        lines.append(f'      <NbOfTxs>1</NbOfTxs>')
        lines.append(f'      <Cdtr><Nm>{cobro.cliente.nombre_razon_social}</Nm></Cdtr>')
        lines.append(f'      <CdtrAcct><Id><IBAN>{cobro.cliente.iban or ""}</IBAN></Id></CdtrAcct>')
        lines.append(f'      <Ccy>EUR</Ccy>')
        lines.append(f'      <ReqdColltnDt>{cobro.proximo_cobro.isoformat()}</ReqdColltnDt>')
        lines.append(f'      <CdtrSchmeId><Id><PrvtId><Othr><Id>{cobro.cliente.nif_cif}</Id></Othr></PrvtId></Id></CdtrSchmeId>')
        lines.append(f'      <DrctDbtTxInf>')
        lines.append(f'        <InstdAmt Ccy="EUR">{cobro.importe:.2f}</InstdAmt>')
        lines.append(f'        <Dbtr><Nm>{cobro.cliente.nombre_razon_social}</Nm></Dbtr>')
        lines.append(f'        <DbtrAcct><Id><IBAN>{cobro.cliente.iban or ""}</IBAN></Id></DbtrAcct>')
        lines.append(f'        <RmtInf><Ustrd>{cobro.concepto}</Ustrd></RmtInf>')
        lines.append(f'      </DrctDbtTxInf>')
        lines.append(f'    </PmtInf>')

    lines.append('  </CstmrDrctDbtInitn>')
    lines.append('</Document>')

    xml_content = '\n'.join(lines)
    from django.core.files.base import ContentFile
    remesa.archivo_xml.save(f'remesa_{remesa.id}.xml', ContentFile(xml_content.encode('utf-8')))
    remesa.estado = 'GENERADA'
    remesa.total_importe = sum(c.importe for c in cobros)
    remesa.num_ordenes = cobros.count()
    remesa.save()

    return xml_content
