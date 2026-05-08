"use client"

import { useState } from "react"
import { AlertTriangle, ChevronDown, ChevronUp } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { useAnalysis } from "@/lib/analysis-context"

export function RiskAnalysis() {
  const { currentAnalysis } = useAnalysis()
  const [showDetail, setShowDetail] = useState(false)

  if (!currentAnalysis) {
    return (
      <Card className="p-8 text-center">
        <p className="text-muted-foreground">
          Analiz sonucu görüntülemek için soldan bir belge seçin.
        </p>
      </Card>
    )
  }

  // ✅ ÖZETLERİ HER İHTİMALE KARŞI ÇEK
  const highRiskSummary =
    currentAnalysis.summary?.riskli_ozet ??
    currentAnalysis.summary?.risky_summary ??
    currentAnalysis.riskli_ozet ??
    "Özet bulunamadı."

  const detailedSummary =
    currentAnalysis.summary?.detayli_ozet ??
    currentAnalysis.detayli_ozet ??
    "Detaylı özet henüz oluşturulmadı."

  return (
    <div className="space-y-4">
      {/* 🔴 YÜKSEK RİSK ÖZET */}
      <Card className="p-6 border-red-500/30 bg-red-500/5">
        <div className="flex items-center gap-3 mb-3">
          <AlertTriangle className="h-5 w-5 text-red-600" />
          {/* senin istediğin gibi: “Yüksek risk içeren maddeler” yazmayalım */}
          <h3 className="text-lg font-semibold">
            Yüksek Risk Analizi
          </h3>
        </div>
        <p className="text-sm leading-relaxed">
          {highRiskSummary}
        </p>
      </Card>

      {/* 🟠 DETAY BUTONU */}
      <Button
        variant="outline"
        className="w-full justify-between"
        onClick={() => setShowDetail((v) => !v)}
      >
        <span>Detaylı Analiz</span>
        {showDetail ? <ChevronUp /> : <ChevronDown />}
      </Button>

      {/* 🟠 DETAYLI ÖZET */}
      {showDetail && (
        <Card className="p-6 border-orange-500/30 bg-orange-500/5">
          <p className="text-sm leading-relaxed">
            {detailedSummary}
          </p>
        </Card>
      )}
    </div>
  )
}
