"use client"

import React, { createContext, useContext, useEffect, useMemo, useState } from "react"

type Theme = "light" | "dark"

type ThemeContextValue = {
  theme: Theme
  toggleTheme: () => void
  setTheme: (t: Theme) => void
}

const ThemeContext = createContext<ThemeContextValue | null>(null)

export function ThemeProvider({ children }: { children: React.ReactNode }) {
  const [theme, setThemeState] = useState<Theme>("light")

  // ilk açılış: localStorage'dan oku
  useEffect(() => {
    try {
      const saved = localStorage.getItem("theme")
      if (saved === "dark" || saved === "light") {
        setThemeState(saved)
      }
    } catch {}
  }, [])

  // theme değişince html class + localStorage
  useEffect(() => {
    const root = document.documentElement
    root.classList.toggle("dark", theme === "dark")

    try {
      localStorage.setItem("theme", theme)
    } catch {}
  }, [theme])

  const setTheme = (t: Theme) => setThemeState(t)

  const toggleTheme = () => {
    setThemeState((prev) => (prev === "dark" ? "light" : "dark"))
  }

  const value = useMemo(() => ({ theme, toggleTheme, setTheme }), [theme])

  return <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>
}

export function useTheme() {
  const ctx = useContext(ThemeContext)
  if (!ctx) throw new Error("useTheme must be used inside ThemeProvider")
  return ctx
}
