"use client"

import React, { createContext, useCallback, useContext, useEffect, useState } from "react"
import { useAuth } from "./auth-context"

export type DocumentItem = {
  id: number
  file_name: string
  status?: string
  created_at?: string
}

/** /api/analysis/{id} response - esnek tip */
export type AnalysisReport = {
  document_id: number
  filename?: string
  file_name?: string
  status?: string

  // bazı backend'ler summary'yi burada tutabilir
  riskli_ozet?: string | null
  detayli_ozet?: string | null

  sentences?: Array<{
    id: number
    text?: string
    original_text?: string
    sequence_number?: number
    order_index?: number
    analysis?: {
      explanation?: string
      confidence?: number
      risk_label?: number
      confidence_score?: number
    }
  }>

  // swagger’daki şema: summary altında
  summary?: {
    risky_summary?: string | null
    safe_summary?: string | null
    total_sentences?: number
    risky_sentences?: number
    safe_sentences?: number

    // bazı backend’ler bunu summary içine de koyuyor
    riskli_ozet?: string | null
    detayli_ozet?: string | null
  } | null
}

type AnalysisContextType = {
  documents: DocumentItem[]
  currentAnalysis: AnalysisReport | null
  isUploading: boolean
  isAnalyzing: boolean

  handleUpload: (file: File) => Promise<void>
  fetchReport: (documentId: number) => Promise<void>
  deleteDocument: (documentId: number) => Promise<void>
}

const AnalysisContext = createContext<AnalysisContextType | undefined>(undefined)

const API_BASE = "http://localhost:8000"

function authHeaders(token: string) {
  return { Authorization: `Bearer ${token}` }
}

async function fetchWithSlashFallback(urlNoSlash: string, init: RequestInit): Promise<Response> {
  const res1 = await fetch(urlNoSlash, init)

  if (res1.status === 307 || res1.status === 308) {
    const urlWithSlash = urlNoSlash.endsWith("/") ? urlNoSlash : `${urlNoSlash}/`
    return fetch(urlWithSlash, init)
  }

  if (res1.status === 404) {
    const urlWithSlash = urlNoSlash.endsWith("/") ? urlNoSlash : `${urlNoSlash}/`
    return fetch(urlWithSlash, init)
  }

  return res1
}

export function AnalysisProvider({ children }: { children: React.ReactNode }) {
  const { token } = useAuth()

  const [documents, setDocuments] = useState<DocumentItem[]>([])
  const [currentAnalysis, setCurrentAnalysis] = useState<AnalysisReport | null>(null)
  const [isUploading, setIsUploading] = useState(false)
  const [isAnalyzing, setIsAnalyzing] = useState(false)

  const fetchDocuments = useCallback(async () => {
    if (!token) return
    try {
      const res = await fetchWithSlashFallback(`${API_BASE}/api/documents`, {
        headers: authHeaders(token),
      })
      if (!res.ok) return
      const data = await res.json()
      const list = (data?.items ?? data) as DocumentItem[]
      setDocuments(Array.isArray(list) ? list : [])
    } catch (e) {
      console.error("Doküman listesi alınamadı:", e)
    }
  }, [token])

  useEffect(() => {
    fetchDocuments()
  }, [fetchDocuments])

  const fetchReport = useCallback(
    async (documentId: number) => {
      if (!token) return
      setIsAnalyzing(true)
      try {
        const res = await fetchWithSlashFallback(`${API_BASE}/api/documents/${documentId}/full-report`, {
          headers: authHeaders(token),
        })
        if (!res.ok) return
        const data = (await res.json()) as AnalysisReport
        setCurrentAnalysis(data)
      } catch (e) {
        console.error("Rapor çekilemedi:", e)
      } finally {
        setIsAnalyzing(false)
      }
    },
    [token]
  )

  const handleUpload = useCallback(
    async (file: File) => {
      if (!token) return
      setIsUploading(true)

      try {
        const formData = new FormData()
        formData.append("file", file)

        const uploadRes = await fetchWithSlashFallback(`${API_BASE}/api/documents/upload`, {
          method: "POST",
          headers: authHeaders(token),
          body: formData,
        })
        if (!uploadRes.ok) throw new Error("Upload failed")

        const uploadData = await uploadRes.json()
        const documentId: number = uploadData.document_id ?? uploadData.id

        await fetchDocuments()

        await fetchWithSlashFallback(`${API_BASE}/api/documents/${documentId}/analyze`, {
          method: "POST",
          headers: authHeaders(token),
        })

        const poll = setInterval(async () => {
          try {
            const res = await fetchWithSlashFallback(`${API_BASE}/api/documents/${documentId}/full-report`, {
              headers: authHeaders(token),
            })
            if (!res.ok) return

            const data = (await res.json()) as AnalysisReport
            setCurrentAnalysis(data)

            const st = (data.status ?? "").toLowerCase()
            if (st === "completed") {
              clearInterval(poll)
              await fetchDocuments()
            }
          } catch {}
        }, 1200)

        setTimeout(() => clearInterval(poll), 120000)
      } catch (e) {
        console.error("Yükleme/analiz hatası:", e)
      } finally {
        setIsUploading(false)
      }
    },
    [token, fetchDocuments]
  )

  const deleteDocument = useCallback(
    async (documentId: number) => {
      if (!token) return
      try {
        const res = await fetchWithSlashFallback(`${API_BASE}/api/documents/${documentId}`, {
          method: "DELETE",
          headers: authHeaders(token),
        })

        if (!res.ok && res.status !== 204) return

        setDocuments((prev) => prev.filter((d) => d.id !== documentId))
        setCurrentAnalysis((prev) => (prev?.document_id === documentId ? null : prev))
      } catch (e) {
        console.error("Silme hatası:", e)
      }
    },
    [token]
  )

  return (
    <AnalysisContext.Provider
      value={{
        documents,
        currentAnalysis,
        isUploading,
        isAnalyzing,
        handleUpload,
        fetchReport,
        deleteDocument,
      }}
    >
      {children}
    </AnalysisContext.Provider>
  )
}

export function useAnalysis() {
  const ctx = useContext(AnalysisContext)
  if (!ctx) throw new Error("useAnalysis must be used inside AnalysisProvider")
  return ctx
}
