"use client"
import { useState } from "react"
import { useRouter } from "next/navigation"
import { authAPI } from "@/lib/api"

export default function LoginPage() {
  const router = useRouter()
  const [form, setForm] = useState({ email:"", password:"" })
  const [error, setError] = useState("")
  const [loading, setLoading] = useState(false)

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true); setError("")
    try {
      const res = await authAPI.login(form.email, form.password)
      localStorage.setItem("puce_kpi_token", res.data.access_token)
      localStorage.setItem("puce_kpi_user",  JSON.stringify(res.data.user))
      const rol = res.data.user.rol
      router.push(rol === "tecnico" ? "/tecnico" : "/dashboard")
    } catch (err: any) {
      setError(err.response?.data?.detail || "Error de conexión")
    } finally { setLoading(false) }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-950 to-blue-800 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-md overflow-hidden">
        {/* Header */}
        <div className="bg-blue-900 p-8 text-center">
          <h1 className="text-yellow-400 font-bold text-xl leading-tight">
            PONTIFICIA UNIVERSIDAD<br/>CATÓLICA DEL ECUADOR
          </h1>
          <p className="text-blue-300 text-sm mt-2">
            Departamento de Tecnología de la Información
          </p>
          <div className="mt-4 bg-yellow-500 text-blue-900 text-xs font-bold px-4 py-1 rounded-full inline-block">
            Sistema KPI 2026
          </div>
        </div>

        {/* Form */}
        <form onSubmit={submit} className="p-8 space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Correo institucional
            </label>
            <input
              type="email" required
              placeholder="tu.nombre@puce.edu.ec"
              className="w-full border border-gray-300 rounded-lg px-4 py-2.5 focus:outline-none focus:ring-2 focus:ring-blue-500"
              value={form.email}
              onChange={e => setForm({...form, email:e.target.value})}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Contraseña
            </label>
            <input
              type="password" required
              placeholder="••••••••"
              className="w-full border border-gray-300 rounded-lg px-4 py-2.5 focus:outline-none focus:ring-2 focus:ring-blue-500"
              value={form.password}
              onChange={e => setForm({...form, password:e.target.value})}
            />
          </div>

          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 text-sm rounded-lg px-4 py-2">
              {error}
            </div>
          )}

          <button
            type="submit" disabled={loading}
            className="w-full bg-blue-900 hover:bg-blue-800 text-white font-semibold py-3 rounded-lg transition disabled:opacity-50"
          >
            {loading ? "Ingresando…" : "Ingresar al Sistema"}
          </button>
        </form>
      </div>
    </div>
  )
}
