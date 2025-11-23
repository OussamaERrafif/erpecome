"use client"

import { useSession } from "next-auth/react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Skeleton } from "@/components/ui/skeleton"
import { useState } from "react"

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1"

export function AuthenticatedApiExample() {
  const { data: session, status } = useSession()
  const [userData, setUserData] = useState<any>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const fetchUserData = async () => {
    if (!session?.accessToken) {
      setError("No access token available")
      return
    }

    setLoading(true)
    setError(null)

    try {
      const response = await fetch(`${API_URL}/auth/me`, {
        headers: {
          Authorization: `Bearer ${session.accessToken}`,
        },
      })

      if (!response.ok) {
        throw new Error("Failed to fetch user data")
      }

      const data = await response.json()
      setUserData(data)
    } catch (err: any) {
      setError(err.message || "An error occurred")
    } finally {
      setLoading(false)
    }
  }

  if (status === "loading") {
    return (
      <Card>
        <CardHeader>
          <Skeleton className="h-6 w-1/3" />
          <Skeleton className="h-4 w-1/2" />
        </CardHeader>
        <CardContent>
          <Skeleton className="h-10 w-full" />
        </CardContent>
      </Card>
    )
  }

  if (status === "unauthenticated") {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Authenticated API Call Example</CardTitle>
          <CardDescription>Please sign in to use this feature</CardDescription>
        </CardHeader>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Authenticated API Call Example</CardTitle>
        <CardDescription>
          This demonstrates making authenticated API calls to the FastAPI backend
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <Button onClick={fetchUserData} disabled={loading}>
          {loading ? "Loading..." : "Fetch User Data from API"}
        </Button>

        {error && (
          <div className="p-4 bg-red-50 text-red-600 rounded-md">
            Error: {error}
          </div>
        )}

        {userData && (
          <div className="p-4 bg-gray-50 rounded-md">
            <h3 className="font-semibold mb-2">User Data from Backend:</h3>
            <pre className="text-xs overflow-auto">
              {JSON.stringify(userData, null, 2)}
            </pre>
          </div>
        )}

        <div className="p-4 bg-blue-50 rounded-md">
          <h3 className="font-semibold mb-2">Session Info:</h3>
          <div className="text-sm space-y-1">
            <p><strong>User:</strong> {session?.user?.email}</p>
            <p><strong>Name:</strong> {session?.user?.name}</p>
            <p><strong>Has Access Token:</strong> {session?.accessToken ? "✅ Yes" : "❌ No"}</p>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
