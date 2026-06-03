import os
from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from app.core.config import settings
from app.services.kpi_service import calcular_stats_tecnico, MESES_ES
from app.models.usuario import Usuario
from app.models.kpi import KPI, EstadoEnum
from sqlalchemy import extract

def _fl(c): return PatternFill("solid", fgColor=c)
def _fn(c="FFFFFF", sz=10, bold=False): return Font(name="Calibri", size=sz, bold=bold, color=c)
def _al(h="center", v="center"): return Alignment(horizontal=h, vertical=v)
def _bd():
    s = Side(style="thin", color="CCCCCC")
    return Border(left=s, right=s, top=s, bottom=s)

def generar_excel_reporte(db: Session, mes: int, anio: int) -> str:
    os.makedirs(settings.REPORTS_DIR, exist_ok=True)
    filename = f"PUCE_TI_KPI_{anio}_{mes:02d}.xlsx"
    filepath = os.path.join(settings.REPORTS_DIR, filename)

    wb = Workbook()
    ws = wb.active
    ws.title = "Reporte Mensual"
    ws.sheet_view.showGridLines = False

    # Encabezado
    ws.merge_cells("A1:G1")
    ws["A1"] = "PONTIFICIA UNIVERSIDAD CATÓLICA DEL ECUADOR"
    ws["A1"].font = _fn("E8C547", 14, True)
    ws["A1"].fill = _fl("001B4D")
    ws["A1"].alignment = _al()
    ws.row_dimensions[1].height = 36

    ws.merge_cells("A2:G2")
    ws["A2"] = f"DEPARTAMENTO TI — Reporte KPI {MESES_ES[mes]} {anio}"
    ws["A2"].font = _fn("FFFFFF", 12, True)
    ws["A2"].fill = _fl("002B80")
    ws["A2"].alignment = _al()
    ws.row_dimensions[2].height = 28

    # Encabezados tabla
    headers = ["Técnico", "Completado", "En Proceso", "Pendiente", "Prob. Técnico", "Total", "% Cumpl."]
    widths   = [22, 14, 14, 14, 16, 10, 12]
    for i, (h, w) in enumerate(zip(headers, widths)):
        col = chr(65 + i)
        ws.column_dimensions[col].width = w
        c = ws[f"{col}4"]
        c.value = h; c.fill = _fl("001B4D")
        c.font = _fn("E8C547", 10, True); c.alignment = _al(); c.border = _bd()

    tecnicos = db.query(Usuario).filter(Usuario.activo == True, Usuario.rol == "tecnico").all()
    tot = dict(completados=0, en_proceso=0, pendientes=0, problemas=0, total=0)

    for ri, t in enumerate(tecnicos, start=5):
        stats = calcular_stats_tecnico(db, t.id, mes=mes, anio=anio)
        bg = "F7F9FC" if ri % 2 == 0 else "FFFFFF"
        row = [t.nombre_completo, stats["completados"], stats["en_proceso"],
               stats["pendientes"], stats["problemas"], stats["total"],
               f"{stats['pct_cumplimiento']}%"]
        for ci, val in enumerate(row):
            col = chr(65 + ci)
            c = ws[f"{col}{ri}"]
            c.value = val; c.fill = _fl(bg)
            c.font = _fn("3D4F6B", 10, bold=(ci == 0)); c.alignment = _al(); c.border = _bd()
        for k in ["completados", "en_proceso", "pendientes", "problemas", "total"]:
            tot[k] += stats[k]

    tot_row = len(tecnicos) + 5
    pct_tot = round(tot["completados"] / tot["total"] * 100, 1) if tot["total"] > 0 else 0
    for ci, val in enumerate([
        "TOTAL DEPARTAMENTO", tot["completados"], tot["en_proceso"],
        tot["pendientes"], tot["problemas"], tot["total"], f"{pct_tot}%"
    ]):
        col = chr(65 + ci)
        c = ws[f"{col}{tot_row}"]
        c.value = val; c.fill = _fl("002B80")
        c.font = _fn("FFFFFF", 10, True); c.alignment = _al(); c.border = _bd()

    wb.save(filepath)
    return filepath

def generar_pdf_reporte(db: Session, mes: int, anio: int) -> str:
    os.makedirs(settings.REPORTS_DIR, exist_ok=True)
    filename = f"PUCE_TI_KPI_{anio}_{mes:02d}.pdf"
    filepath = os.path.join(settings.REPORTS_DIR, filename)

    doc = SimpleDocTemplate(filepath, pagesize=A4,
                            leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()

    titulo_style = ParagraphStyle("titulo", parent=styles["Title"],
                                  fontSize=16, textColor=colors.HexColor("#001B4D"),
                                  spaceAfter=4, alignment=TA_CENTER)
    sub_style = ParagraphStyle("sub", parent=styles["Normal"],
                               fontSize=12, textColor=colors.HexColor("#002B80"),
                               spaceAfter=2, alignment=TA_CENTER)
    body_style = ParagraphStyle("body", parent=styles["Normal"],
                                fontSize=10, textColor=colors.HexColor("#3D4F6B"),
                                spaceAfter=6)

    story = [
        Paragraph("PONTIFICIA UNIVERSIDAD CATÓLICA DEL ECUADOR", titulo_style),
        Paragraph("Departamento de Tecnología de la Información", sub_style),
        Paragraph(f"Reporte KPI — {MESES_ES[mes]} {anio}", sub_style),
        Spacer(1, 0.5*cm),
    ]

    tecnicos = db.query(Usuario).filter(Usuario.activo == True, Usuario.rol == "tecnico").all()
    AZUL = colors.HexColor("#001B4D")
    AZUL2 = colors.HexColor("#002B80")
    DORADO = colors.HexColor("#E8C547")
    GRIS = colors.HexColor("#F7F9FC")

    data = [["Técnico", "Completado", "En Proceso", "Pendiente", "Prob.", "Total", "% Cumpl."]]
    tot = dict(completados=0, en_proceso=0, pendientes=0, problemas=0, total=0)
    for t in tecnicos:
        s = calcular_stats_tecnico(db, t.id, mes=mes, anio=anio)
        data.append([t.nombre_completo, s["completados"], s["en_proceso"],
                     s["pendientes"], s["problemas"], s["total"],
                     f"{s['pct_cumplimiento']}%"])
        for k in tot: tot[k] += s[k]

    pct_tot = round(tot["completados"] / tot["total"] * 100, 1) if tot["total"] > 0 else 0
    data.append(["TOTAL DPTO", tot["completados"], tot["en_proceso"],
                 tot["pendientes"], tot["problemas"], tot["total"], f"{pct_tot}%"])

    col_widths = [5.5*cm, 2.5*cm, 2.5*cm, 2.5*cm, 2*cm, 2*cm, 2.5*cm]
    table = Table(data, colWidths=col_widths, repeatRows=1)

    style_cmds = [
        ("BACKGROUND", (0,0), (-1,0), AZUL),
        ("TEXTCOLOR",  (0,0), (-1,0), DORADO),
        ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",   (0,0), (-1,-1), 9),
        ("ALIGN",      (0,0), (-1,-1), "CENTER"),
        ("ALIGN",      (0,1), (0,-1), "LEFT"),
        ("GRID",       (0,0), (-1,-1), 0.5, colors.HexColor("#D1DCF0")),
        ("BACKGROUND", (0,-1), (-1,-1), AZUL2),
        ("TEXTCOLOR",  (0,-1), (-1,-1), colors.white),
        ("FONTNAME",   (0,-1), (-1,-1), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0,1), (-1,-2), [colors.white, GRIS]),
    ]
    table.setStyle(TableStyle(style_cmds))
    story.append(table)
    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph(
        f"Generado automáticamente el {datetime.now().strftime('%d/%m/%Y %H:%M')} "
        "— Sistema KPI PUCE TI", body_style
    ))
    doc.build(story)
    return filepath
