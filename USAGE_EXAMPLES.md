# Authentication Usage Examples

## Table of Contents
1. [Checking Authentication Status](#checking-authentication-status)
2. [Protected Components](#protected-components)
3. [Making Authenticated API Calls](#making-authenticated-api-calls)
4. [Using User Information](#using-user-information)
5. [Logout Functionality](#logout-functionality)
6. [Backend Protected Routes](#backend-protected-routes)

---

## Checking Authentication Status

### Basic Check
```tsx
"use client"

import { useSession } from "next-auth/react"

export function MyComponent() {
  const { data: session, status } = useSession()

  if (status === "loading") {
    return <div>Loading...</div>
  }

  if (status === "unauthenticated") {
    return <div>Please sign in</div>
  }

  return <div>Hello {session?.user?.name}!</div>
}
```

### With Loading Skeleton
```tsx
"use client"

import { useSession } from "next-auth/react"
import { Skeleton } from "@/components/ui/skeleton"

export function MyComponent() {
  const { data: session, status } = useSession()

  if (status === "loading") {
    return (
      <div className="space-y-2">
        <Skeleton className="h-4 w-[250px]" />
        <Skeleton className="h-4 w-[200px]" />
      </div>
    )
  }

  if (!session) {
    return <div>Please sign in to continue</div>
  }

  return <div>Welcome back, {session.user?.name}!</div>
}
```

---

## Protected Components

### Wrapper Component
```tsx
"use client"

import { useSession } from "next-auth/react"
import { useRouter } from "next/navigation"
import { useEffect } from "react"

export function ProtectedComponent({ children }: { children: React.ReactNode }) {
  const { data: session, status } = useSession()
  const router = useRouter()

  useEffect(() => {
    if (status === "unauthenticated") {
      router.push("/auth/login")
    }
  }, [status, router])

  if (status === "loading") {
    return <div>Loading...</div>
  }

  if (!session) {
    return null
  }

  return <>{children}</>
}
```

### Usage
```tsx
export function AdminPanel() {
  return (
    <ProtectedComponent>
      <div>Protected admin content here</div>
    </ProtectedComponent>
  )
}
```

---

## Making Authenticated API Calls

### Using RTK Query (Recommended)
All RTK Query calls automatically include authentication:

```tsx
import { useGetUsersQuery } from "@/lib/store/services/usersApi"

export function UsersList() {
  const { data: users, isLoading, error } = useGetUsersQuery()

  // The request automatically includes:
  // Authorization: Bearer <access_token>

  if (isLoading) return <div>Loading...</div>
  if (error) return <div>Error loading users</div>

  return (
    <ul>
      {users?.map(user => (
        <li key={user.id}>{user.email}</li>
      ))}
    </ul>
  )
}
```

### Using Fetch Directly
```tsx
"use client"

import { useSession } from "next-auth/react"

export function DirectAPICall() {
  const { data: session } = useSession()

  const fetchData = async () => {
    if (!session?.accessToken) return

    const response = await fetch("http://localhost:8000/api/v1/auth/me", {
      headers: {
        "Authorization": `Bearer ${session.accessToken}`,
      },
    })

    const data = await response.json()
    console.log(data)
  }

  return <button onClick={fetchData}>Fetch User Data</button>
}
```

### Using Axios
```tsx
import axios from "axios"
import { useSession } from "next-auth/react"

export function AxiosExample() {
  const { data: session } = useSession()

  const fetchData = async () => {
    if (!session?.accessToken) return

    try {
      const response = await axios.get(
        "http://localhost:8000/api/v1/auth/me",
        {
          headers: {
            Authorization: `Bearer ${session.accessToken}`,
          },
        }
      )
      console.log(response.data)
    } catch (error) {
      console.error("Error:", error)
    }
  }

  return <button onClick={fetchData}>Fetch with Axios</button>
}
```

---

## Using User Information

### Display User Info
```tsx
"use client"

import { useSession } from "next-auth/react"
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar"

export function UserProfile() {
  const { data: session } = useSession()

  if (!session?.user) return null

  const user = session.user
  const initials = user.name
    ?.split(" ")
    .map(n => n[0])
    .join("")
    .toUpperCase() || "U"

  return (
    <div className="flex items-center gap-3">
      <Avatar>
        <AvatarImage src={user.image || ""} />
        <AvatarFallback>{initials}</AvatarFallback>
      </Avatar>
      <div>
        <p className="font-medium">{user.name}</p>
        <p className="text-sm text-gray-500">{user.email}</p>
      </div>
    </div>
  )
}
```

### Access Custom User Fields
```tsx
"use client"

import { useSession } from "next-auth/react"

export function CustomUserFields() {
  const { data: session } = useSession()

  if (!session?.user) return null

  const user = session.user as any // Cast to access custom fields

  return (
    <div>
      <p>First Name: {user.first_name}</p>
      <p>Last Name: {user.last_name}</p>
      <p>Active: {user.is_active ? "Yes" : "No"}</p>
      <p>Verified: {user.is_verified ? "Yes" : "No"}</p>
      {user.phone && <p>Phone: {user.phone}</p>}
    </div>
  )
}
```

---

## Logout Functionality

### Simple Logout Button
```tsx
import { signOut } from "next-auth/react"
import { Button } from "@/components/ui/button"

export function LogoutButton() {
  return (
    <Button onClick={() => signOut()}>
      Sign Out
    </Button>
  )
}
```

### Logout with Redirect
```tsx
import { signOut } from "next-auth/react"
import { Button } from "@/components/ui/button"

export function LogoutButton() {
  return (
    <Button onClick={() => signOut({ callbackUrl: "/auth/login" })}>
      Sign Out
    </Button>
  )
}
```

### Logout with Confirmation
```tsx
import { signOut } from "next-auth/react"
import { Button } from "@/components/ui/button"
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog"

export function LogoutButton() {
  return (
    <AlertDialog>
      <AlertDialogTrigger asChild>
        <Button variant="outline">Sign Out</Button>
      </AlertDialogTrigger>
      <AlertDialogContent>
        <AlertDialogHeader>
          <AlertDialogTitle>Are you sure?</AlertDialogTitle>
          <AlertDialogDescription>
            You will be logged out of your account.
          </AlertDialogDescription>
        </AlertDialogHeader>
        <AlertDialogFooter>
          <AlertDialogCancel>Cancel</AlertDialogCancel>
          <AlertDialogAction onClick={() => signOut()}>
            Sign Out
          </AlertDialogAction>
        </AlertDialogFooter>
      </AlertDialogContent>
    </AlertDialog>
  )
}
```

---

## Backend Protected Routes

### Basic Protected Route
```python
from fastapi import APIRouter, Depends
from utils.auth import get_current_active_user
from models.users import User

router = APIRouter()

@router.get("/protected-data")
async def get_protected_data(
    current_user: User = Depends(get_current_active_user)
):
    return {
        "message": f"Hello {current_user.email}",
        "user_id": str(current_user.id)
    }
```

### Check Specific Permissions
```python
from fastapi import APIRouter, Depends, HTTPException, status
from utils.auth import get_current_active_user
from models.users import User

router = APIRouter()

@router.post("/admin-only")
async def admin_only_route(
    current_user: User = Depends(get_current_active_user)
):
    # Check if user has admin role
    if not current_user.has_role("admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    return {"message": "Admin action completed"}
```

### Optional Authentication
```python
from typing import Optional
from fastapi import APIRouter, Depends
from utils.auth import get_current_user
from models.users import User

router = APIRouter()

@router.get("/optional-auth")
async def optional_auth(
    current_user: Optional[User] = Depends(get_current_user)
):
    if current_user:
        return {"message": f"Hello {current_user.email}"}
    else:
        return {"message": "Hello guest"}
```

### Get User ID from Token
```python
from fastapi import APIRouter, Depends
from utils.auth import get_current_active_user
from models.users import User

router = APIRouter()

@router.get("/my-orders")
async def get_my_orders(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    # Get orders for the authenticated user
    orders = db.query(Order).filter(
        Order.user_id == current_user.id
    ).all()
    
    return orders
```

---

## Advanced Examples

### Conditional Rendering Based on Auth
```tsx
"use client"

import { useSession } from "next-auth/react"
import Link from "next/link"
import { Button } from "@/components/ui/button"

export function Navigation() {
  const { data: session } = useSession()

  return (
    <nav className="flex gap-4 items-center">
      <Link href="/">Home</Link>
      <Link href="/products">Products</Link>
      
      {session ? (
        <>
          <Link href="/profile">Profile</Link>
          <Link href="/orders">My Orders</Link>
          {(session.user as any)?.is_admin && (
            <Link href="/admin">Admin</Link>
          )}
        </>
      ) : (
        <>
          <Button asChild variant="ghost">
            <Link href="/auth/login">Login</Link>
          </Button>
          <Button asChild>
            <Link href="/auth/register">Sign Up</Link>
          </Button>
        </>
      )}
    </nav>
  )
}
```

### Role-Based Component Rendering
```tsx
"use client"

import { useSession } from "next-auth/react"

export function RoleBasedComponent() {
  const { data: session } = useSession()
  const user = session?.user as any

  return (
    <div>
      {user?.is_admin && (
        <div>Admin-only content</div>
      )}
      
      {user?.is_verified && (
        <div>Verified users see this</div>
      )}
      
      {user?.is_active && (
        <div>Active users see this</div>
      )}
    </div>
  )
}
```

---

## Tips & Best Practices

1. **Always check loading state** before rendering authenticated content
2. **Use TypeScript types** for better type safety
3. **Handle errors gracefully** in API calls
4. **Use RTK Query** for automatic caching and request management
5. **Keep tokens secure** - never log them or expose in client-side code
6. **Implement refresh logic** for better UX
7. **Use middleware** for route protection instead of manual checks
8. **Test authentication flows** thoroughly

---

For more examples, see:
- `components/user-nav.tsx` - User navigation dropdown
- `app/profile/page.tsx` - Profile page example
- `components/examples/authenticated-api-example.tsx` - API call example
