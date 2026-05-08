"use client"

import type React from "react"
import { useState, useCallback } from "react"
import { Upload, FileText, X, Loader2 } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { useAnalysis } from "@/lib/analysis-context"
import { cn } from "@/lib/utils"

export function DocumentUpload() {
  const [isDragging, setIsDragging] = useState(false)
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const { handleUpload, isUploading } = useAnalysis()

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault(); setIsDragging(true);
  }, [])

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault(); setIsDragging(false);
    const file = e.dataTransfer.files[0];
    if (file?.type === "application/pdf") setSelectedFile(file);
  }, [])

  const onAnalyzeClick = async () => {
    if (!selectedFile) return
    await handleUpload(selectedFile)
    setSelectedFile(null)
  }

  return (
    <Card className="p-6 border-border/50 shadow-sm bg-card">
      <h2 className="text-lg font-semibold text-foreground mb-4">Yeni Belge Ekle</h2>
      <div
        onDragOver={handleDragOver}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
        className={cn(
          "relative border-2 border-dashed rounded-xl p-10 transition-all text-center",
          isDragging ? "border-primary bg-primary/5" : "border-border hover:border-muted-foreground/20",
          selectedFile && "border-primary/40 bg-primary/5",
        )}
      >
        {selectedFile ? (
          <div className="flex items-center justify-center gap-4">
            <FileText className="h-10 w-10 text-primary" />
            <div className="text-left">
              <p className="font-medium truncate max-w-[200px]">{selectedFile.name}</p>
              <p className="text-xs text-muted-foreground">{(selectedFile.size / 1024).toFixed(1)} KB</p>
            </div>
            <button onClick={() => setSelectedFile(null)} className="p-1 hover:bg-destructive/10 rounded-full">
              <X className="h-5 w-5 text-destructive" />
            </button>
          </div>
        ) : (
          <div className="cursor-pointer">
            <Upload className="h-10 w-10 text-muted-foreground mx-auto mb-3" />
            <p className="text-sm font-medium">PDF sürükleyin veya tıklayın</p>
            <input type="file" onChange={(e) => setSelectedFile(e.target.files?.[0] || null)} className="absolute inset-0 w-full h-full opacity-0 cursor-pointer" accept=".pdf" />
          </div>
        )}
      </div>

      <Button 
        onClick={onAnalyzeClick} 
        disabled={!selectedFile || isUploading} 
        className="w-full mt-4 h-12 text-md font-semibold transition-all"
      >
        {isUploading ? (
          <><Loader2 className="mr-2 h-5 w-5 animate-spin" /> Hazırlanıyor...</>
        ) : (
          "Belgeyi Yükle ve Analize Hazırla"
        )}
      </Button>
    </Card>
  )
}