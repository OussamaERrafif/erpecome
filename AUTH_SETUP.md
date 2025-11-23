# Authentication Setup Guide

This project includes full authentication integration between the FastAPI backend and Next.js frontend using NextAuth.js.

## 🔐 Features

- **User Registration & Login** with email and password
- **JWT-based Authentication** with access and refresh tokens
- **Protected Routes** on both frontend and backend
- **Session Management** using NextAuth.js
- **Automatic Token Refresh** when access token expires
- **RTK Query Integration** with automatic auth headers

## 🚀 Setup Instructions

### Backend Setup

1. **Install Dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Configure Environment Variables**
   
   Update `backend/utils/auth.py` and change the `SECRET_KEY`:
   ```python
   SECRET_KEY = "your-secret-key-here-change-in-production"
   ```
   
   In production, use a strong random secret key:
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

3. **Run the Backend Server**
   ```bash
   python main.py
   # or
   uvicorn app:app --reload
   ```
   
   The API will be available at `http://localhost:8000`
   API docs at `http://localhost:8000/api/docs`

### Frontend Setup

1. **Install Dependencies**
   ```bash
   cd frontend
   pnpm install
   ```

2. **Configure Environment Variables**
   
   A `.env.local` file has been created with:
   ```env
   NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
   NEXTAUTH_SECRET=your-secret-key-change-this-in-production
   NEXTAUTH_URL=http://localhost:3000
   ```
   
   Generate a secure `NEXTAUTH_SECRET` for production:
   ```bash
   openssl rand -base64 32
   ```

3. **Run the Frontend**
   ```bash
   pnpm dev
   ```
   
   The app will be available at `http://localhost:3000`

## 📋 API Endpoints

### Authentication Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register a new user |
| POST | `/api/v1/auth/login` | Login with email/password |
| POST | `/api/v1/auth/refresh` | Refresh access token |
| GET | `/api/v1/auth/me` | Get current user info |
| POST | `/api/v1/auth/change-password` | Change user password |

### Example Request - Register

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123",
    "first_name": "John",
    "last_name": "Doe",
    "phone": "+1234567890"
  }'
```

### Example Request - Login

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123"
  }'
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "uuid-here",
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "is_active": true,
    "is_verified": false
  }
}
```

## 🎨 Frontend Pages

### Authentication Pages

- `/auth/login` - User login page
- `/auth/register` - User registration page
- `/profile` - User profile page (protected)

### Using the UserNav Component

Add the `UserNav` component to your navigation:

```tsx
import { UserNav } from "@/components/user-nav"

export function Navbar() {
  return (
    <nav className="flex items-center justify-between p-4">
      <div>Logo</div>
      <UserNav />
    </nav>
  )
}
```

## 🔒 Protected Routes

### Frontend

Protected routes are automatically handled by the middleware in `middleware.ts`. Routes starting with `/admin`, `/profile`, or `/orders` require authentication.

To add more protected routes, update the `protectedRoutes` array:

```typescript
const protectedRoutes = ["/admin", "/profile", "/orders", "/settings"]
```

### Backend

Use the `get_current_user` or `get_current_active_user` dependency:

```python
from utils.auth import get_current_active_user
from models.users import User

@router.get("/protected-endpoint")
async def protected_route(
    current_user: User = Depends(get_current_active_user)
):
    return {"message": f"Hello {current_user.email}"}
```

## 🔧 Using Authentication in Components

### Check Authentication Status

```tsx
"use client"

import { useSession } from "next-auth/react"

export function MyComponent() {
  const { data: session, status } = useSession()

  if (status === "loading") {
    return <div>Loading...</div>
  }

  if (!session) {
    return <div>Please sign in</div>
  }

  return <div>Welcome {session.user?.name}</div>
}
```

### Sign Out

```tsx
import { signOut } from "next-auth/react"

<Button onClick={() => signOut({ callbackUrl: "/" })}>
  Sign Out
</Button>
```

## 🔄 RTK Query with Authentication

All RTK Query requests automatically include the JWT token in the Authorization header. The base API configuration handles this in `lib/store/services/baseApi.ts`.

Example usage:

```tsx
import { useGetUsersQuery } from "@/lib/store/services/usersApi"

export function UsersList() {
  const { data: users, isLoading } = useGetUsersQuery()
  
  // The request will automatically include:
  // Authorization: Bearer <access_token>
  
  return <div>{/* render users */}</div>
}
```

## 🎯 Token Refresh

Token refresh is handled automatically:

1. **Frontend**: The `baseApi` detects 401 errors and attempts to refresh the token
2. **Backend**: Refresh tokens are valid for 7 days (configurable in `utils/auth.py`)

To change token expiration times:

```python
# In backend/utils/auth.py
ACCESS_TOKEN_EXPIRE_MINUTES = 30  # Change as needed
REFRESH_TOKEN_EXPIRE_DAYS = 7     # Change as needed
```

## 🐛 Troubleshooting

### CORS Issues

If you encounter CORS errors, ensure the backend CORS middleware allows your frontend origin:

```python
# In backend/app.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Session Not Persisting

Make sure `NEXTAUTH_SECRET` is set in `.env.local` and the same secret is used across deployments.

### 401 Unauthorized Errors

1. Check if the token is being sent in requests (Network tab in DevTools)
2. Verify the backend SECRET_KEY matches between registration and login
3. Check token expiration times

## 📝 Security Best Practices

1. **Use HTTPS in production** - Never send tokens over HTTP
2. **Rotate secrets regularly** - Change SECRET_KEY and NEXTAUTH_SECRET periodically
3. **Implement rate limiting** - Already included in the backend middleware
4. **Use strong passwords** - Consider adding password strength requirements
5. **Enable email verification** - Verify user emails before allowing full access
6. **Add 2FA** - Consider implementing two-factor authentication for sensitive operations

## 🎓 Next Steps

- Implement email verification workflow
- Add password reset functionality
- Implement OAuth providers (Google, GitHub, etc.)
- Add role-based access control (RBAC) - already supported in the User model
- Implement session management and device tracking
- Add audit logging for authentication events
