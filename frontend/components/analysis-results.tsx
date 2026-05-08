"use client"

import { useAnalysis } from "@/lib/analysis-context"
import { Loader2, CheckCircle2 } from "lucide-react"
import { Card } from "@/components/ui/card"

export function AnalysisResults() {
  const { currentAnalysis } = useAnalysis()

  // Belge seçilmediyse artık hiç bir şey gösterme
  // (senin istediğin UX: belge yükleyince zaten otomatik seçili)
  if (!currentAnalysis) return null

  const status = currentAnalysis.status?.toLowerCase?.() ?? ""

  if (status === "processing" || status === "pending") {
    return (
      <Card className="p-8 text-center">
        <Loader2 className="h-8 w-8 animate-spin mx-auto mb-3 text-muted-foreground" />
        <p className="text-sm font-medium">Belge analiz ediliyor...</p>
        <p className="text-xs text-muted-foreground mt-2">
          Lütfen bekleyin, işlem biraz sürebilir.
        </p>
      </Card>
    )
  }

  if (status === "failed") {
    return (
      <Card className="p-8 text-center">
        <p className="text-sm font-medium text-destructive">
          Analiz sırasında bir hata oluştu.
        </p>
        <p className="text-xs text-muted-foreground mt-2">
          Lütfen tekrar deneyin veya farklı bir belge yükleyin.
        </p>
      </Card>
    )
  }

  // completed
  return (
    <Card className="p-6 flex items-start gap-3">
      <CheckCircle2 className="h-5 w-5 mt-0.5 text-primary" />
      <div>
        <p className="text-sm font-medium">Analiz tamamlandı</p>
        <p className="text-xs text-muted-foreground mt-1">
          Özetler aşağıda görüntülenir.
        </p>
      </div>
    </Card>
  )
}
