"use client"

import { DocumentUpload } from "@/components/document-upload"
import { AnalysisResults } from "@/components/analysis-results"
import { RiskAnalysis } from "@/components/risk-analysis"
import { Separator } from "@/components/ui/separator"

export function DashboardContent() {
  return (
    <div className="p-6 space-y-8">
      {/* 📤 Dosya Yükleme */}
      <section className="space-y-4">
        <h2 className="text-xl font-bold">Belge Yükle</h2>
        <DocumentUpload />
      </section>

      <Separator />

      {/* 📊 Analiz Raporu */}
      <section className="space-y-6 min-h-[500px]">
        <h2 className="text-xl font-bold">Analiz Raporu</h2>

        {/* İşleniyor / bitti durumu */}
        <AnalysisResults />

        {/* Riskli & Orta Risk Özetleri */}
        <RiskAnalysis />
      </section>
    </div>
  )
}
