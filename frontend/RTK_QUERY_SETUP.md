# RTK Query with OpenAPI Code Generation

This project uses RTK Query with automatic code generation from the FastAPI OpenAPI schema.

## ✅ Setup Complete

RTK Query has been successfully integrated with OpenAPI code generation!

## Quick Start

### 1. Start your FastAPI backend
```bash
cd backend
python -m uvicorn main:app --reload
```

### 2. Generate API code from OpenAPI schema
```bash
cd frontend
pnpm run codegen
```

This will:
- Fetch the OpenAPI schema from `http://localhost:8000/openapi.json`
- Generate TypeScript types and RTK Query hooks
- Create `lib/store/services/generatedApi.ts` with all endpoints

### 3. Use generated hooks in your components
```tsx
'use client';

import { useGetProductsApiV1ProductsGetQuery } from '@/lib/store/services/generatedApi';

export default function ProductsPage() {
  const { data, isLoading } = useGetProductsApiV1ProductsGetQuery({
    skip: 0,
    limit: 20,
  });

  if (isLoading) return <div>Loading...</div>;

  return (
    <div>
      {data?.items?.map(product => (
        <div key={product.id}>{product.name}</div>
      ))}
    </div>
  );
}
```

## Configuration Files

### `openapi-config.js`
```javascript
{
  schemaFile: 'http://localhost:8000/openapi.json',  // Your FastAPI OpenAPI endpoint
  apiFile: './lib/store/services/emptyApi.ts',       // Base API file
  apiImport: 'emptySplitApi',                         // Import name from base API
  outputFile: './lib/store/services/generatedApi.ts', // Generated output
  exportName: 'generatedApi',                         // Export name
  hooks: true,                                        // Generate React hooks
  tag: true,                                          // Generate cache tags
}
```

### Environment Variables

Create `.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Advanced Usage Examples

See `lib/store/services/usage-examples.tsx` for comprehensive examples including:

1. **Fetching Data** - Basic queries with loading states
2. **Mutations** - Create, update, delete operations
3. **Cart Management** - Real-world shopping cart example
4. **Dependent Queries** - Fetch related data
5. **Optimistic Updates** - Update UI before server response
6. **Conditional Fetching** - Skip queries based on conditions
7. **Polling** - Real-time data updates
8. **Health Checks** - API monitoring

## Authentication

The API automatically includes JWT tokens from `localStorage`:
- `access_token`: Used for authenticated requests
- `refresh_token`: Used to refresh expired tokens

The base API (`emptyApi.ts`) handles:
- ✅ Automatic token injection in headers
- ✅ Automatic token refresh on 401 errors
- ✅ Redirect to login on refresh failure

Example login flow:
```tsx
import { useLoginApiV1AuthLoginPostMutation } from '@/lib/store/services/generatedApi';

const [login] = useLoginApiV1AuthLoginPostMutation();

const handleLogin = async (username: string, password: string) => {
  try {
    const result = await login({ 
      body: { username, password } 
    }).unwrap();
    
    localStorage.setItem('access_token', result.access_token);
    localStorage.setItem('refresh_token', result.refresh_token);
  } catch (err) {
    console.error('Login failed:', err);
  }
};
```

## Regenerating API

Whenever your FastAPI backend API changes:

1. Update your FastAPI endpoints
2. Run `pnpm run codegen` to regenerate the frontend API code
3. All TypeScript types and hooks will be updated automatically

## Cache Management

RTK Query automatically manages cache and refetching:
- Automatic cache invalidation using tags
- Refetch on focus/reconnect
- Optimistic updates
- Normalized cache

## Folder Structure

```
lib/
├── store/
│   ├── services/
│   │   ├── emptyApi.ts         # Base API with auth
│   │   └── generatedApi.ts     # Generated from OpenAPI (gitignored)
│   ├── store.ts                # Redux store configuration
│   ├── StoreProvider.tsx       # React provider
│   └── hooks.ts                # Typed Redux hooks
└── types/
    └── api.ts                  # Shared types (optional)
```

## Notes

- The generated file `lib/store/services/generatedApi.ts` should be gitignored
- Run codegen after pulling changes if the backend API was updated
- All endpoints are strongly typed based on your FastAPI schemas
