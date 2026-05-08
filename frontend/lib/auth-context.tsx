"use client"

import React, { createContext, useContext, useState, useEffect, ReactNode } from "react"

type AuthContextType = {
  token: string | null
  user: any | null
  isLoading: boolean
  login: (username: string, pass: string) => Promise<boolean>
  register: (fName: string, lName: string, user: string, pass: string) => Promise<boolean>
  logout: () => void
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(null)
  const [user, setUser] = useState<any | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    const savedToken = localStorage.getItem("legal_token")
    if (savedToken) {
      setToken(savedToken)
      setUser({ loggedIn: true })
    }
    setIsLoading(false)
  }, [])

  const login = async (username: string, pass: string): Promise<boolean> => {
    try {
      const response = await fetch("http://localhost:8000/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password: pass }),
      })
      if (!response.ok) return false
      const data = await response.json()
      localStorage.setItem("legal_token", data.access_token)
      setToken(data.access_token)
      setUser({ username })
      return true
    } catch (error) { return false }
  }

  const register = async (fName: string, lName: string, user: string, pass: string): Promise<boolean> => {
    try {
      const response = await fetch("http://localhost:8000/api/auth/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: user, password: pass, full_name: `${fName} ${lName}` }),
      })
      return response.ok
    } catch (error) { return false }
  }

  const logout = () => {
    localStorage.removeItem("legal_token")
    setToken(null)
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ token, user, isLoading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) throw new Error("useAuth must be used within AuthProvider")
  return context
}