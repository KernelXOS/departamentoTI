import axios from "axios"

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000",
  timeout: 15000,
})

// Agregar token JWT en cada request
api.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("puce_kpi_token")
    if (token) config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Redirigir al login si el token expiró
api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401 && typeof window !== "undefined") {
      localStorage.removeItem("puce_kpi_token")
      localStorage.removeItem("puce_kpi_user")
      window.location.href = "/login"
    }
    return Promise.reject(err)
  }
)

export default api

// ─── Endpoints tipados ──────────────────────────────────────────────────────
export const authAPI = {
  login:  (email: string, password: string) =>
    api.post("/api/auth/login", { email, password }),
  me:     () => api.get("/api/auth/me"),
  cambiarPassword: (data: any) => api.post("/api/auth/cambiar-password", data),
}

export const kpiAPI = {
  crear:      (data: any) => api.post("/api/kpis", data),
  listar:     (params?: any) => api.get("/api/kpis", { params }),
  actualizar: (id: number, data: any) => api.put(`/api/kpis/${id}`, data),
  eliminar:   (id: number) => api.delete(`/api/kpis/${id}`),
  dashboard:  (anio?: number) => api.get("/api/kpis/dashboard", { params: { anio } }),
  stats:      (tecnicoId: number, params?: any) =>
    api.get(`/api/kpis/stats/tecnico/${tecnicoId}`, { params }),
  misActividades: () => api.get("/api/kpis/mis-actividades"),
}

export const reportesAPI = {
  descargarExcel: (mes: number, anio: number) =>
    api.get("/api/reportes/descargar/excel", {
      params: { mes, anio }, responseType: "blob"
    }),
  descargarPDF: (mes: number, anio: number) =>
    api.get("/api/reportes/descargar/pdf", {
      params: { mes, anio }, responseType: "blob"
    }),
  enviar: (mes: number, anio: number) =>
    api.post("/api/reportes/enviar", null, { params: { mes, anio } }),
}

export const usuariosAPI = {
  listar:     () => api.get("/api/usuarios"),
  crear:      (data: any) => api.post("/api/usuarios", data),
  actualizar: (id: number, data: any) => api.put(`/api/usuarios/${id}`, data),
}
