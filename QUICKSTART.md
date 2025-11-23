# 🚀 Quick Start Guide - Authentication System

## Prerequisites
- Python 3.8+ installed
- Node.js 16+ installed  
- pnpm installed (`npm install -g pnpm`)

## 1️⃣ Start the Backend (Terminal 1)

```powershell
cd backend

# Install dependencies (first time only)
pip install -r requirements.txt

# Start the server
python main.py
```

**Backend will run on:** http://localhost:8000  
**API Docs:** http://localhost:8000/api/docs

## 2️⃣ Start the Frontend (Terminal 2)

```powershell
cd frontend

# Install dependencies (first time only)
pnpm install

# Start the dev server
pnpm dev
```

**Frontend will run on:** http://localhost:3000

## 3️⃣ Test the Authentication

### Option A: Use the Web Interface

1. **Register a new account:**
   - Go to http://localhost:3000/auth/register
   - Fill in: email, password, first name, last name
   - Click "Create account"
   - You'll be automatically logged in

2. **Login:**
   - Go to http://localhost:3000/auth/login
   - Enter your email and password
   - Click "Sign in"

3. **View Profile:**
   - Go to http://localhost:3000/profile
   - See your user information

4. **Access Admin Area:**
   - Go to http://localhost:3000/admin
   - Admin pages are protected (requires authentication)

### Option B: Test with API Script

```powershell
cd backend
python test_auth.py
```

This will test:
- ✅ User registration
- ✅ User login
- ✅ Getting current user
- ✅ Token refresh
- ✅ Protected routes

### Option C: Test with cURL

**Register:**
```powershell
curl -X POST http://localhost:8000/api/v1/auth/register `
  -H "Content-Type: application/json" `
  -d '{\"email\":\"user@example.com\",\"password\":\"password123\",\"first_name\":\"John\",\"last_name\":\"Doe\"}'
```

**Login:**
```powershell
curl -X POST http://localhost:8000/api/v1/auth/login `
  -H "Content-Type: application/json" `
  -d '{\"email\":\"user@example.com\",\"password\":\"password123\"}'
```

Copy the `access_token` from the response, then:

**Get Current User:**
```powershell
curl http://localhost:8000/api/v1/auth/me `
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN_HERE"
```

## 4️⃣ Key Features to Try

### User Navigation Component
- Click on your avatar (top right)
- See profile options
- Test logout

### Protected Routes
Try accessing these URLs:
- `/profile` - Your profile page
- `/admin` - Admin dashboard
- `/admin/orders` - Orders management

All redirect to login if not authenticated!

### RTK Query Integration
All API calls in the admin panel now automatically include your JWT token:
- Orders API
- Users API
- Products API
- etc.

## 🔍 Debugging

### Backend Not Starting?
```powershell
# Check if port 8000 is in use
netstat -ano | findstr :8000

# If needed, change port in main.py
```

### Frontend Not Starting?
```powershell
# Clear cache and reinstall
cd frontend
rm -r node_modules
rm pnpm-lock.yaml
pnpm install
```

### Login Not Working?
1. Check backend is running (http://localhost:8000/api/docs)
2. Check browser console for errors
3. Verify CORS is enabled in backend
4. Check `.env.local` has correct API URL

### Token Issues?
1. Clear browser cookies/local storage
2. Generate new NEXTAUTH_SECRET
3. Restart both servers

## 📁 Key Files

### Backend
- `backend/routers/auth.py` - Auth endpoints
- `backend/utils/auth.py` - Auth utilities
- `backend/schemas/auth.py` - Request/response models

### Frontend
- `frontend/lib/auth.ts` - NextAuth config
- `frontend/app/auth/login/page.tsx` - Login page
- `frontend/app/auth/register/page.tsx` - Register page
- `frontend/middleware.ts` - Route protection
- `frontend/.env.local` - Environment variables

## 🎯 Next Steps

Once everything is working:

1. **Change Secret Keys** (in production)
   - Backend: `SECRET_KEY` in `utils/auth.py`
   - Frontend: `NEXTAUTH_SECRET` in `.env.local`

2. **Configure CORS** (in production)
   - Update `allow_origins` in `backend/app.py`

3. **Add More Features**
   - Email verification
   - Password reset
   - OAuth providers (Google, GitHub)
   - Two-factor authentication

## 📚 Documentation

- Full setup guide: `AUTH_SETUP.md`
- Integration details: `INTEGRATION_SUMMARY.md`
- API documentation: http://localhost:8000/api/docs

## 🆘 Need Help?

1. Check the error messages in terminal/console
2. Review the documentation files
3. Test with the API docs at http://localhost:8000/api/docs
4. Use the test script: `python backend/test_auth.py`

---

**That's it! You're ready to go! 🎉**
