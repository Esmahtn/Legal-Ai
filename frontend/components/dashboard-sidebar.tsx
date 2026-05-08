"use client"

import { Scale, FileText, LogOut, Trash2 } from "lucide-react"
import { useAuth } from "@/lib/auth-context"
import { useAnalysis } from "@/lib/analysis-context"
import { cn } from "@/lib/utils"
import { useRouter } from "next/navigation"

export function DashboardSidebar() {
  const { logout } = useAuth()
  const { documents = [], currentAnalysis, fetchReport, deleteDocument } = useAnalysis()
  const router = useRouter()

  const handleLogout = () => {
    logout()
    router.push("/")
  }

  const activeId =
    currentAnalysis?.document_id ?? null

  return (
    <aside className="w-64 h-screen bg-sidebar border-r border-sidebar-border flex flex-col">
      {/* Logo */}
      <div className="p-6 border-b border-sidebar-border">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-primary/10">
            <Scale className="h-6 w-6 text-sidebar-foreground" />
          </div>
          <h1 className="text-xl font-semibold text-sidebar-foreground">LegalAI</h1>
        </div>
      </div>

      {/* Analiz Geçmişi */}
      <div className="flex-1 overflow-hidden flex flex-col p-4">
        <h2 className="text-xs font-medium text-muted-foreground uppercase tracking-wider mb-3">
          Analiz Geçmişi
        </h2>

        <div className="flex-1 overflow-y-auto space-y-2 px-1">
          {documents.length === 0 ? (
            <p className="text-sm text-muted-foreground py-4 text-center italic">
              Henüz analiz yapılmadı
            </p>
          ) : (
            documents.map((doc) => {
              const isActive = activeId === doc.id

              const dateText = doc.created_at
                ? new Date(doc.created_at).toLocaleDateString()
                : ""

              return (
                <div
                  key={doc.id}
                  className={cn(
                    "w-full rounded-lg transition-all duration-200 group",
                    isActive ? "bg-sidebar-accent shadow-sm" : "bg-transparent hover:bg-sidebar-accent/50"
                  )}
                >
                  {/* ✅ DIV YAPILDI (button değil) */}
                  <div
                    onClick={() => fetchReport(doc.id)}
                    className="w-full p-3 text-left cursor-pointer"
                  >
                    <div className="flex items-start gap-3">
                      <FileText className="h-4 w-4 mt-0.5 text-muted-foreground group-hover:text-sidebar-foreground" />
                      <div className="min-w-0 flex-1">
                        <p className="text-sm font-medium text-sidebar-foreground truncate">
                          {doc.file_name}
                        </p>
                        <p className="text-xs text-muted-foreground mt-0.5 truncate">
                          {dateText ? `${dateText} • ${doc.status ?? ""}` : (doc.status ?? "")}
                        </p>
                      </div>

                      {/* ✅ SİL BUTONU (artık dış button yok) */}
                      <button
                        type="button"
                        onClick={(e) => {
                          e.stopPropagation()  // Parent div'e tıklama gitmesin
                          const ok = confirm(`"${doc.file_name}" silinsin mi?`)
                          if (!ok) return
                          deleteDocument(doc.id)
                        }}
                        className={cn(
                          "p-2 rounded-md",
                          "opacity-0 group-hover:opacity-100 transition-opacity",
                          "hover:bg-destructive/10 hover:text-destructive"
                        )}
                        title="Sil"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                  </div>
                </div>
              )
            })
          )}
        </div>
      </div>

      {/* Alt Kullanıcı Alanı */}
      <div className="p-4 border-t border-sidebar-border bg-sidebar-accent/10">
        <div className="flex items-center justify-between">
          <div className="min-w-0 flex-1">
            <p className="text-sm font-semibold text-sidebar-foreground">Hesabım</p>
            <p className="text-xs text-muted-foreground hover:text-primary cursor-pointer underline-offset-2 hover:underline">
              Ayarları Yönet
            </p>
          </div>

          <button
            onClick={handleLogout}
            className="p-2 rounded-lg hover:bg-destructive/10 hover:text-destructive transition-all"
            title="Çıkış Yap"
          >
            <LogOut className="h-4 w-4" />
          </button>
        </div>
      </div>
    </aside>
  )
}