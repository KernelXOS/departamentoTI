"use client"
import { useEffect, useState } from "react"
import { kpiAPI } from "@/lib/api"
import { CheckCircle, Clock, AlertTriangle, XCircle, Plus, Trash2 } from "lucide-react"

const ESTADOS = [
  { val:"Completado",       label:"✅ Completado",       color:"bg-green-100 text-green-800"  },
  { val:"En Proceso",       label:"🔄 En Proceso",       color:"bg-cyan-100 text-cyan-800"    },
  { val:"Pendiente",        label:"⏳ Pendiente",         color:"bg-orange-100 text-orange-800"},
  { val:"Problema Técnico", label:"❌ Problema Técnico",  color:"bg-red-100 text-red-800"      },
]
const MESES = ["","Ene","Feb","Mar","Abr","May","Jun","Jul","Ago","Sep","Oct","Nov","Dic"]

export default function TecnicoPage() {
  const [actividades, setActs] = useState<string[]>([])
  const [kpis, setKpis]        = useState<any[]>([])
  const [mes]                  = useState(new Date().getMonth()+1)
  const [anio]                 = useState(new Date().getFullYear())
  const [user, setUser]        = useState<any>(null)
  const [form, setForm]        = useState({
    fecha: new Date().toISOString().split("T")[0],
    actividad: "", descripcion: "", link_evidencia: "", estado: "Pendiente"
  })
  const [guardando, setGuardando] = useState(false)
  const [msg, setMsg]             = useState("")

  useEffect(() => {
    const u = JSON.parse(localStorage.getItem("puce_kpi_user") || "{}")
    setUser(u)
    kpiAPI.misActividades().then(r => setActs(r.data.actividades))
    cargarKpis()
  }, [])

  const cargarKpis = async () => {
    const res = await kpiAPI.listar({ mes, anio })
    setKpis(res.data)
  }

  const guardar = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!form.actividad) return
    setGuardando(true); setMsg("")
    try {
      await kpiAPI.crear(form)
      setMsg("✅ KPI registrado correctamente")
      setForm({...form, actividad:"", descripcion:"", link_evidencia:"", estado:"Pendiente"})
      cargarKpis()
    } catch { setMsg("❌ Error al guardar") }
    finally { setGuardando(false) }
  }

  const eliminar = async (id: number) => {
    if (!confirm("¿Eliminar este KPI?")) return
    await kpiAPI.eliminar(id)
    cargarKpis()
  }

  const stats = {
    total:       kpis.length,
    completados: kpis.filter(k => k.estado === "Completado").length,
    en_proceso:  kpis.filter(k => k.estado === "En Proceso").length,
    pendientes:  kpis.filter(k => k.estado === "Pendiente").length,
    problemas:   kpis.filter(k => k.estado === "Problema Técnico").length,
  }
  const pct = stats.total > 0 ? Math.round(stats.completados / stats.total * 100) : 0

  return (
    <div className="p-6 space-y-6 max-w-5xl mx-auto">
      {/* Header */}
      <div className="bg-blue-900 rounded-xl p-5 text-white">
        <h1 className="text-yellow-400 font-bold text-lg">PUCE — Sistema KPI</h1>
        <p className="text-blue-200 text-sm mt-1">
          Bienvenido, <strong>{user?.nombre} {user?.apellido}</strong> · {user?.cargo}
        </p>
        <p className="text-blue-300 text-xs mt-1">{MESES[mes]} {anio}</p>
      </div>

      {/* Mini stats */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
        {[
          {label:"Total",       val:stats.total,       color:"bg-blue-800"  },
          {label:"Completados", val:stats.completados, color:"bg-green-700" },
          {label:"En Proceso",  val:stats.en_proceso,  color:"bg-cyan-600"  },
          {label:"Pendientes",  val:stats.pendientes,  color:"bg-orange-500"},
          {label:"% Cumpl.",    val:`${pct}%`,         color:"bg-yellow-600"},
        ].map(s=>(
          <div key={s.label} className={`${s.color} text-white rounded-lg p-3 text-center`}>
            <div className="text-xl font-bold">{s.val}</div>
            <div className="text-xs opacity-80">{s.label}</div>
          </div>
        ))}
      </div>

      {/* Formulario nuevo KPI */}
      <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
        <div className="bg-blue-800 px-5 py-3 flex items-center gap-2">
          <Plus className="text-yellow-400 w-4 h-4"/>
          <h2 className="text-white font-semibold text-sm">Registrar nueva actividad KPI</h2>
        </div>
        <form onSubmit={guardar} className="p-5 grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="text-xs font-medium text-gray-600 mb-1 block">Fecha</label>
            <input type="date" required
              className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              value={form.fecha}
              onChange={e=>setForm({...form,fecha:e.target.value})}
            />
          </div>
          <div>
            <label className="text-xs font-medium text-gray-600 mb-1 block">Estado</label>
            <select
              className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              value={form.estado}
              onChange={e=>setForm({...form,estado:e.target.value})}
            >
              {ESTADOS.map(s=><option key={s.val} value={s.val}>{s.label}</option>)}
            </select>
          </div>
          <div className="md:col-span-2">
            <label className="text-xs font-medium text-gray-600 mb-1 block">Actividad KPI</label>
            <select required
              className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              value={form.actividad}
              onChange={e=>setForm({...form,actividad:e.target.value})}
            >
              <option value="">— Seleccionar actividad —</option>
              {actividades.map(a=><option key={a} value={a}>{a}</option>)}
            </select>
          </div>
          <div className="md:col-span-2">
            <label className="text-xs font-medium text-gray-600 mb-1 block">Descripción detallada</label>
            <textarea rows={3}
              className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none"
              placeholder="Describe qué hiciste en detalle…"
              value={form.descripcion}
              onChange={e=>setForm({...form,descripcion:e.target.value})}
            />
          </div>
          <div className="md:col-span-2">
            <label className="text-xs font-medium text-gray-600 mb-1 block">Link de evidencia (opcional)</label>
            <input type="url"
              className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="https://..."
              value={form.link_evidencia}
              onChange={e=>setForm({...form,link_evidencia:e.target.value})}
            />
          </div>
          <div className="md:col-span-2 flex items-center gap-4">
            <button type="submit" disabled={guardando}
              className="bg-blue-900 hover:bg-blue-800 text-white px-6 py-2 rounded-lg text-sm font-medium transition disabled:opacity-50">
              {guardando ? "Guardando…" : "Guardar KPI"}
            </button>
            {msg && <span className="text-sm">{msg}</span>}
          </div>
        </form>
      </div>

      {/* Lista de KPIs del mes */}
      <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
        <div className="bg-blue-900 px-5 py-3">
          <h2 className="text-white font-semibold text-sm">
            Mis KPIs — {MESES[mes]} {anio} ({kpis.length} registros)
          </h2>
        </div>
        <div className="divide-y divide-gray-100">
          {kpis.length === 0 && (
            <p className="text-gray-400 text-sm text-center py-8">
              No hay KPIs registrados este mes
            </p>
          )}
          {kpis.map((k: any) => {
            const est = ESTADOS.find(e => e.val === k.estado)
            return (
              <div key={k.id} className="px-5 py-4 flex items-start gap-4 hover:bg-gray-50">
                <div className="flex-1">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="text-xs text-gray-400">
                      {new Date(k.fecha).toLocaleDateString("es-EC")}
                    </span>
                    <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${est?.color}`}>
                      {est?.label}
                    </span>
                  </div>
                  <p className="text-sm font-medium text-blue-900 mt-1">{k.actividad}</p>
                  {k.descripcion && <p className="text-xs text-gray-500 mt-0.5">{k.descripcion}</p>}
                  {k.observacion && (
                    <p className="text-xs text-blue-600 mt-1 italic">
                      📝 Coordinador: {k.observacion}
                    </p>
                  )}
                </div>
                <button onClick={()=>eliminar(k.id)}
                  className="text-gray-300 hover:text-red-500 transition">
                  <Trash2 className="w-4 h-4"/>
                </button>
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}
