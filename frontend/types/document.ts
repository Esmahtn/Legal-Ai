export type DocumentStatus = "PENDING" | "PROCESSING" | "COMPLETED" | "FAILED"

export type DocumentItem = {
  id: number
  file_name: string
  status: DocumentStatus
  created_at?: string
}
