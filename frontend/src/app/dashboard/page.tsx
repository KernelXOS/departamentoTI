"use client"
import { useEffect, useState } from "react"
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer,
  PieChart, Pie, Cell, LineChart, Line, CartesianGrid
} from "recharts"
import { kpiAPI, reportesAPI } from "@/lib/api"
import { Download, Send, RefreshCw, TrendingUp, CheckCircle, Clock, AlertTriangle, XCircle, Users } from "lucide-react"

const COLORES_PIE  = ["#198754","#17A2B8","#FD7E14","#DC3545"]
const MESES = ["","Ene","Feb","Mar","Abr","May","Jun","Jul","Ago","Sep","Oct","Nov","Dic"]

export default function DashboardPage() {
  const [data, setData]     = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [mes, setMes]       = useState(new Date().getMonth())
  const [anio]              = useState(new Date().getFullYear())
  const [enviando, setEnv]  = useState(false)

  const cargar = async () => {
    setLoading(true)
    try {
      const res = await kpiAPI.dashboard(anio)
      setData(res.data)
    } finally { setLoading(false) }
  }

  useEffect(() => { cargar() }, [])

  const descargar = async (tipo: "excel"|"pdf") => {
    const fn = tipo === "excel" ? reportesAPI.descargarExcel : reportesAPI.descargarPDF
    const res = await fn(mes, anio)
    const url = URL.createObjectURL(new Blob([res.data]))
    const a = document.createElement("a")
    a.href = url; a.download = `PUCE_TI_KPI_${anio}_${String(mes).padStart(2,"0")}.${tipo === "excel" ? "xlsx" : "pdf"}`
    a.click(); URL.revokeObjectURL(url)
  }

  const enviarEmail = async () => {
    setEnv(true)
    try {
      await reportesAPI.enviar(mes, anio)
      alert("✅ Reporte enviado por email correctamente")
    } catch { alert("❌ Error enviando el email") }
    finally { setEnv(false) }
  }

  if (loading) return (
    <div className="flex items-center justify-center h-64">
      <RefreshCw className="animate-spin text-blue-700 w-8 h-8"/>
    </div>
  )
  if (!data) return null

  const kpiCards = [
    { label:"Total Tareas",    val:data.total_tareas,     icon:<Users/>,       color:"bg-blue-800"  },
    { label:"Completadas",     val:data.completadas,      icon:<CheckCircle/>, color:"bg-green-700" },
    { label:"En Proceso",      val:data.en_proceso,       icon:<Clock/>,       color:"bg-cyan-600"  },
    { label:"Pendientes",      val:data.pendientes,       icon:<AlertTriangle/>,color:"bg-orange-500"},
    { label:"Problemas",       val:data.problemas,        icon:<XCircle/>,     color:"bg-red-600"   },
    { label:"% Cumplimiento",  val:`${data.pct_cumplimiento}%`, icon:<TrendingUp/>,color:"bg-yellow-600"},
  ]

  const pieData = [
    { name:"Completado",       value: data.completadas   },
    { name:"En Proceso",       value: data.en_proceso    },
    { name:"Pendiente",        value: data.pendientes    },
    { name:"Problema Técnico", value: data.problemas     },
  ]

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="bg-blue-900 rounded-xl p-6 text-white">
        <h1 className="text-xl font-bold text-yellow-400">
          PONTIFICIA UNIVERSIDAD CATÓLICA DEL ECUADOR
        </h1>
        <p className="text-blue-200 mt-1">
          Departamento de Tecnología de la Información — Dashboard KPIs {anio}
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
        {kpiCards.map((k) => (
          <div key={k.label} className={`${k.color} rounded-xl p-4 text-white text-center`}>
            <div className="flex justify-center mb-2 opacity-80">{k.icon}</div>
            <div className="text-2xl font-bold">{k.val}</div>
            <div className="text-xs mt-1 opacity-80">{k.label}</div>
          </div>
        ))}
      </div>

      {/* Tabla + Acciones */}
      <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
        <div className="bg-blue-900 px-6 py-3 flex items-center justify-between">
          <h2 className="text-white font-semibold">Rendimiento Individual del Equipo TI</h2>
          <div className="flex gap-2">
            <select
              className="text-xs bg-blue-800 text-white rounded px-2 py-1 border border-blue-700"
              value={mes} onChange={e => setMes(Number(e.target.value))}
            >
              {MESES.slice(1).map((m,i) => (
                <option key={i+1} value={i+1}>{m}</option>
              ))}
            </select>
            <button onClick={() => descargar("excel")}
              className="flex items-center gap-1 bg-green-700 hover:bg-green-600 text-white text-xs px-3 py-1 rounded">
              <Download className="w-3 h-3"/> Excel
            </button>
            <button onClick={() => descargar("pdf")}
              className="flex items-center gap-1 bg-red-700 hover:bg-red-600 text-white text-xs px-3 py-1 rounded">
              <Download className="w-3 h-3"/> PDF
            </button>
            <button onClick={enviarEmail} disabled={enviando}
              className="flex items-center gap-1 bg-yellow-600 hover:bg-yellow-500 text-white text-xs px-3 py-1 rounded">
              <Send className="w-3 h-3"/> {enviando ? "Enviando…" : "Email"}
            </button>
          </div>
        </div>
        <table className="w-full text-sm">
          <thead className="bg-blue-800 text-white">
            <tr>
              {["Técnico","✅ Completado","🔄 En Proceso","⏳ Pendiente","❌ Problema","Total","% Cumpl."].map(h=>(
                <th key={h} className="px-4 py-3 text-center font-medium">{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {data.por_tecnico.map((t: any, i: number) => {
              const pct = t.pct_cumplimiento
              const bg  = pct >= 80 ? "bg-green-50" : pct >= 50 ? "bg-yellow-50" : "bg-red-50"
              const txt = pct >= 80 ? "text-green-700" : pct >= 50 ? "text-yellow-700" : "text-red-700"
              return (
                <tr key={t.tecnico_id} className={i%2===0 ? "bg-white":"bg-gray-50"}>
                  <td className="px-4 py-3 font-medium text-blue-900">{t.tecnico_nombre}</td>
                  <td className="px-4 py-3 text-center">{t.completados}</td>
                  <td className="px-4 py-3 text-center">{t.en_proceso}</td>
                  <td className="px-4 py-3 text-center">{t.pendientes}</td>
                  <td className="px-4 py-3 text-center">{t.problemas}</td>
                  <td className="px-4 py-3 text-center font-bold">{t.total}</td>
                  <td className={`px-4 py-3 text-center font-bold ${bg} ${txt}`}>{pct}%</td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>

      {/* Gráficos */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Barras por técnico */}
        <div className="bg-white rounded-xl border border-gray-200 p-4">
          <h3 className="font-semibold text-blue-900 mb-4">Tareas por Técnico y Estado</h3>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={data.por_tecnico} margin={{left:-10}}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0"/>
              <XAxis dataKey="tecnico_nombre" tick={{fontSize:11}} tickFormatter={n=>n.split(" ")[0]}/>
              <YAxis tick={{fontSize:11}}/>
              <Tooltip/>
              <Legend wrapperStyle={{fontSize:12}}/>
              <Bar dataKey="completados"  name="Completado"  fill="#198754" radius={[3,3,0,0]}/>
              <Bar dataKey="en_proceso"   name="En Proceso"  fill="#17A2B8" radius={[3,3,0,0]}/>
              <Bar dataKey="pendientes"   name="Pendiente"   fill="#FD7E14" radius={[3,3,0,0]}/>
              <Bar dataKey="problemas"    name="Problema"    fill="#DC3545" radius={[3,3,0,0]}/>
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Pastel distribución */}
        <div className="bg-white rounded-xl border border-gray-200 p-4">
          <h3 className="font-semibold text-blue-900 mb-4">Distribución de Estados</h3>
          <ResponsiveContainer width="100%" height={280}>
            <PieChart>
              <Pie data={pieData} cx="50%" cy="50%" outerRadius={100}
                   dataKey="value" label={({name,percent})=>`${name} ${(percent*100).toFixed(0)}%`}
                   labelLine={true}>
                {pieData.map((_,i)=><Cell key={i} fill={COLORES_PIE[i]}/>)}
              </Pie>
              <Tooltip/>
            </PieChart>
          </ResponsiveContainer>
        </div>

        {/* Tendencia mensual */}
        <div className="bg-white rounded-xl border border-gray-200 p-4 lg:col-span-2">
          <h3 className="font-semibold text-blue-900 mb-4">Tendencia Mensual — Completados vs Total</h3>
          <ResponsiveContainer width="100%" height={240}>
            <LineChart data={data.tendencia_mensual}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0"/>
              <XAxis dataKey="mes_nombre" tick={{fontSize:11}}/>
              <YAxis tick={{fontSize:11}}/>
              <Tooltip/>
              <Legend wrapperStyle={{fontSize:12}}/>
              <Line type="monotone" dataKey="total"      name="Total"      stroke="#002B80" strokeWidth={2} dot/>
              <Line type="monotone" dataKey="completados" name="Completados" stroke="#198754" strokeWidth={2} dot/>
              <Line type="monotone" dataKey="pct"         name="% Cumpl."   stroke="#FD7E14" strokeWidth={2} dot strokeDasharray="5 5"/>
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  )
}
