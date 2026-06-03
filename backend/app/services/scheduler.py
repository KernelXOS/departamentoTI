from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
from app.core.database import SessionLocal
from app.services.kpi_service import obtener_dashboard, MESES_ES
from app.services.reporte_service import generar_excel_reporte, generar_pdf_reporte
from app.services.email_service import enviar_reporte_mensual

scheduler = AsyncIOScheduler(timezone="America/Guayaquil")

async def job_reporte_mensual():
    """Corre el 1ro de cada mes a las 7:00 AM hora Ecuador"""
    now = datetime.now()
    mes_anterior = now.month - 1 if now.month > 1 else 12
    anio = now.year if now.month > 1 else now.year - 1

    print(f"🤖 Generando reporte automático: {MESES_ES[mes_anterior]} {anio}")
    db = SessionLocal()
    try:
        dashboard = obtener_dashboard(db, anio=anio)

        datos = {
            "por_tecnico": [t.model_dump() for t in dashboard.por_tecnico],
            "total_completadas": dashboard.completadas,
            "total_en_proceso":  dashboard.en_proceso,
            "total_pendientes":  dashboard.pendientes,
            "total_problemas":   dashboard.problemas,
            "pct_global":        dashboard.pct_cumplimiento,
        }

        xlsx_path = generar_excel_reporte(db, mes_anterior, anio)
        pdf_path  = generar_pdf_reporte(db, mes_anterior, anio)

        ok = await enviar_reporte_mensual(mes_anterior, anio, datos, pdf_path, xlsx_path)
        print(f"{'✅' if ok else '⚠️'} Email {'enviado' if ok else 'con advertencias'}")

    except Exception as e:
        print(f"❌ Error en job reporte mensual: {e}")
    finally:
        db.close()

async def job_recordatorio_diario():
    """Recordatorio diario a las 17:00 si alguien no registró KPIs hoy"""
    from app.models.usuario import Usuario
    from app.models.kpi import KPI
    from app.services.email_service import enviar_email
    from datetime import date

    db = SessionLocal()
    try:
        today = date.today()
        tecnicos = db.query(Usuario).filter(
            Usuario.activo == True, Usuario.rol == "tecnico"
        ).all()

        sin_registro = []
        for t in tecnicos:
            count = db.query(KPI).filter(
                KPI.tecnico_id == t.id,
                KPI.fecha == today
            ).count()
            if count == 0:
                sin_registro.append(t.nombre_completo)

        if sin_registro:
            nombres = ", ".join(sin_registro)
            print(f"📢 Sin registro hoy: {nombres}")
            # Notificar al coordinador
            from app.core.config import settings
            await enviar_email(
                destinatarios=[settings.EMAIL_COORDINADOR],
                asunto=f"⚠️ KPI PUCE TI — {len(sin_registro)} técnicos sin registro hoy",
                html_body=f"""
                <p>Los siguientes técnicos <strong>no registraron actividades hoy
                ({today.strftime('%d/%m/%Y')})</strong>:</p>
                <ul>{"".join(f"<li>{n}</li>" for n in sin_registro)}</ul>
                <p><a href="{settings.FRONTEND_URL}">Ingresar al sistema →</a></p>
                """
            )
    except Exception as e:
        print(f"❌ Error en job recordatorio: {e}")
    finally:
        db.close()

def iniciar_scheduler():
    # Reporte mensual: 1ro de cada mes a las 07:00
    scheduler.add_job(
        job_reporte_mensual,
        CronTrigger(day=1, hour=7, minute=0),
        id="reporte_mensual",
        replace_existing=True
    )
    # Recordatorio diario: lunes a viernes 17:00
    scheduler.add_job(
        job_recordatorio_diario,
        CronTrigger(day_of_week="mon-fri", hour=17, minute=0),
        id="recordatorio_diario",
        replace_existing=True
    )
    scheduler.start()
    print("⏰ Scheduler iniciado: reporte mensual + recordatorio diario")
