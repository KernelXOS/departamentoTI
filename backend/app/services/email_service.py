import asyncio
import aiosmtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from pathlib import Path
from app.core.config import settings
from app.services.kpi_service import MESES_ES

async def enviar_email(
    destinatarios: list[str],
    asunto: str,
    html_body: str,
    adjuntos: list[str] = None
) -> bool:
    if not settings.SMTP_HOST:
        print("⚠️  SMTP no configurado, email omitido")
        return False
    try:
        msg = MIMEMultipart("mixed")
        msg["From"]    = f"{settings.EMAIL_FROM_NAME} <{settings.EMAIL_FROM}>"
        msg["To"]      = ", ".join(destinatarios)
        msg["Subject"] = asunto
        msg.attach(MIMEText(html_body, "html", "utf-8"))

        if adjuntos:
            for path in adjuntos:
                if Path(path).exists():
                    with open(path, "rb") as f:
                        part = MIMEBase("application", "octet-stream")
                        part.set_payload(f.read())
                    encoders.encode_base64(part)
                    part.add_header("Content-Disposition",
                                    f'attachment; filename="{Path(path).name}"')
                    msg.attach(part)

        await aiosmtplib.send(
            msg,
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            username=settings.SMTP_USER,
            password=settings.SMTP_PASSWORD,
            start_tls=True,
        )
        return True
    except Exception as e:
        print(f"❌ Error enviando email: {e}")
        return False

def _html_reporte(mes: int, anio: int, datos: dict) -> str:
    tecnicos_rows = ""
    for t in datos.get("por_tecnico", []):
        color = "#D4EDDA" if t["pct_cumplimiento"] >= 80 else (
                "#FFF0D6" if t["pct_cumplimiento"] >= 50 else "#FFDDE1")
        tecnicos_rows += f"""
        <tr>
            <td style="padding:8px 12px;border-bottom:1px solid #eee">{t['tecnico_nombre']}</td>
            <td style="padding:8px;text-align:center;border-bottom:1px solid #eee">{t['completados']}</td>
            <td style="padding:8px;text-align:center;border-bottom:1px solid #eee">{t['en_proceso']}</td>
            <td style="padding:8px;text-align:center;border-bottom:1px solid #eee">{t['pendientes']}</td>
            <td style="padding:8px;text-align:center;border-bottom:1px solid #eee">{t['problemas']}</td>
            <td style="padding:8px;text-align:center;border-bottom:1px solid #eee;background:{color};font-weight:bold">
                {t['pct_cumplimiento']}%
            </td>
        </tr>"""

    return f"""
    <div style="font-family:Calibri,Arial,sans-serif;max-width:700px;margin:0 auto">
        <div style="background:#001B4D;padding:24px;border-radius:8px 8px 0 0">
            <h1 style="color:#E8C547;margin:0;font-size:20px">
                PONTIFICIA UNIVERSIDAD CATÓLICA DEL ECUADOR
            </h1>
            <p style="color:#fff;margin:6px 0 0;font-size:14px">
                Departamento de Tecnología de la Información — Reporte KPI
            </p>
        </div>
        <div style="background:#002B80;padding:12px 24px">
            <h2 style="color:#fff;margin:0;font-size:16px">
                Reporte Mensual — {MESES_ES[mes]} {anio}
            </h2>
        </div>
        <div style="background:#fff;padding:24px;border:1px solid #eee">
            <h3 style="color:#001B4D;margin:0 0 16px">Resumen del Departamento</h3>
            <table style="width:100%;border-collapse:collapse">
                <tr style="background:#001B4D">
                    <th style="color:#E8C547;padding:10px 12px;text-align:left">Técnico</th>
                    <th style="color:#E8C547;padding:10px 8px;text-align:center">✅ Comp.</th>
                    <th style="color:#E8C547;padding:10px 8px;text-align:center">🔄 Proceso</th>
                    <th style="color:#E8C547;padding:10px 8px;text-align:center">⏳ Pend.</th>
                    <th style="color:#E8C547;padding:10px 8px;text-align:center">❌ Prob.</th>
                    <th style="color:#E8C547;padding:10px 8px;text-align:center">% Cumpl.</th>
                </tr>
                {tecnicos_rows}
                <tr style="background:#002B80">
                    <td style="color:#fff;padding:10px 12px;font-weight:bold">TOTAL DEPTO</td>
                    <td style="color:#fff;padding:10px 8px;text-align:center;font-weight:bold">
                        {datos.get('total_completadas',0)}</td>
                    <td style="color:#fff;padding:10px 8px;text-align:center;font-weight:bold">
                        {datos.get('total_en_proceso',0)}</td>
                    <td style="color:#fff;padding:10px 8px;text-align:center;font-weight:bold">
                        {datos.get('total_pendientes',0)}</td>
                    <td style="color:#fff;padding:10px 8px;text-align:center;font-weight:bold">
                        {datos.get('total_problemas',0)}</td>
                    <td style="color:#fff;padding:10px 8px;text-align:center;font-weight:bold">
                        {datos.get('pct_global',0)}%</td>
                </tr>
            </table>
            <p style="margin:20px 0 0;font-size:12px;color:#888">
                Se adjuntan los archivos Excel y PDF con el detalle completo.<br>
                Accede al sistema en: <a href="{settings.FRONTEND_URL}">{settings.FRONTEND_URL}</a>
            </p>
        </div>
        <div style="background:#001B4D;padding:12px 24px;border-radius:0 0 8px 8px">
            <p style="color:#aaa;margin:0;font-size:11px">
                PUCE — Sistema KPI automático · admision.pucese.edu.ec
            </p>
        </div>
    </div>
    """

async def enviar_reporte_mensual(mes: int, anio: int, datos: dict,
                                  pdf_path: str = None, xlsx_path: str = None) -> bool:
    destinatarios = [settings.EMAIL_COORDINADOR]
    if settings.EMAIL_DIRECTIVOS:
        destinatarios.append(settings.EMAIL_DIRECTIVOS)
    adjuntos = [p for p in [pdf_path, xlsx_path] if p]
    return await enviar_email(
        destinatarios=destinatarios,
        asunto=f"📊 Reporte KPI PUCE TI — {MESES_ES[mes]} {anio}",
        html_body=_html_reporte(mes, anio, datos),
        adjuntos=adjuntos
    )
