# RTK Query Quick Reference

## 🚀 Commands

```bash
# Generate API from OpenAPI schema
pnpm run codegen

# Start development server
pnpm dev

# Build for production
pnpm build
```

## 📖 Common Patterns

### Query (GET)
```tsx
const { data, isLoading, error, refetch } = useGetProductsApiV1ProductsGetQuery({
  skip: 0,
  limit: 20,
});
```

### Mutation (POST/PUT/DELETE)
```tsx
const [createProduct, { isLoading, error }] = useCreateProductApiV1ProductsPostMutation();

await createProduct({ body: { name: 'Product' } }).unwrap();
```

### Conditional Query
```tsx
const { data } = useGetUserApiV1UsersUserIdGetQuery(
  { userId },
  { skip: !userId } // Skip if no userId
);
```

### Polling
```tsx
const { data } = useGetOrderApiV1OrdersOrderIdGetQuery(
  { orderId },
  { pollingInterval: 5000 } // Poll every 5s
);
```

### Manual Refetch
```tsx
const { data, refetch } = useGetProductsApiV1ProductsGetQuery({});

<button onClick={() => refetch()}>Refresh</button>
```

## 🔑 Authentication

### Login
```tsx
const [login] = useLoginApiV1AuthLoginPostMutation();

const result = await login({ body: { username, password } }).unwrap();
localStorage.setItem('access_token', result.access_token);
```

### Logout
```tsx
localStorage.removeItem('access_token');
localStorage.removeItem('refresh_token');
```

## 🏷️ Cache Invalidation

Cache is automatically invalidated by tags. When you create/update/delete, related queries automatically refetch.

## 📂 Import Path

```tsx
import { useGetProductsApiV1ProductsGetQuery } from '@/lib/store/services/generatedApi';
```

## ⚡ Benefits

- ✅ Auto-generated from OpenAPI
- ✅ Type-safe
- ✅ Automatic caching
- ✅ Auto token refresh
- ✅ Optimistic updates
- ✅ Background refetch
