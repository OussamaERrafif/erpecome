"use client"

import { createContext, useContext, useEffect, useState } from "react"
import { useSession } from "next-auth/react"

interface AuthContextType {
  isAuthenticated: boolean
  isLoading: boolean
  user: any
  accessToken?: string
}

const AuthContext = createContext<AuthContextType>({
  isAuthenticated: false,
  isLoading: true,
  user: null,
  accessToken: undefined,
})

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const { data: session, status } = useSession()
  const [authState, setAuthState] = useState<AuthContextType>({
    isAuthenticated: false,
    isLoading: true,
    user: null,
    accessToken: undefined,
  })

  useEffect(() => {
    setAuthState({
      isAuthenticated: status === "authenticated",
      isLoading: status === "loading",
      user: session?.user ?? null,
      accessToken: (session as any)?.accessToken,
    })
  }, [session, status])

  return <AuthContext.Provider value={authState}>{children}</AuthContext.Provider>
}

export const useAuth = () => useContext(AuthContext)
