export type AnalysisStatus = "PENDING" | "PROCESSING" | "COMPLETED" | "FAILED"

export type AnalysisSummary = {
  riskli_ozet?: string | null
  detayli_ozet?: string | null

  // eğer diğer backend versiyonunda bunlar gelirse diye opsiyonel
  risky_summary?: string | null
  safe_summary?: string | null
  total_sentences?: number
  risky_sentences?: number
  safe_sentences?: number
}

export type AnalysisSentence = {
  id: number
  text?: string
  original_text?: string
  sequence_number?: number
  order_index?: number
  bert_risk_score?: number
  risk_flag?: boolean
  analysis?: {
    explanation?: string | null
    llama_explanation?: string | null
    confidence?: number | null
    confidence_score?: number | null
  } | null
}

export type AnalysisReport = {
  document_id: number
  filename?: string
  file_name?: string
  status: AnalysisStatus
  sentences?: AnalysisSentence[]
  summary?: AnalysisSummary | null
}
