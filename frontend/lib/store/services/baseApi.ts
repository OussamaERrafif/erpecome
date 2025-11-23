import { createApi, fetchBaseQuery } from '@reduxjs/toolkit/query/react';
import type { BaseQueryFn, FetchArgs, FetchBaseQueryError } from '@reduxjs/toolkit/query';
import { getSession } from 'next-auth/react';

// Get API URL from environment variable or default to localhost
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

// Base query with authentication
const baseQuery = fetchBaseQuery({
  baseUrl: API_BASE_URL,
  prepareHeaders: async (headers) => {
    // Get token from NextAuth session
    const session = await getSession();
    if (session?.accessToken) {
      headers.set('authorization', `Bearer ${session.accessToken}`);
    }
    return headers;
  },
});

// Base query with re-authentication logic
const baseQueryWithReauth: BaseQueryFn<
  string | FetchArgs,
  unknown,
  FetchBaseQueryError
> = async (args, api, extraOptions) => {
  let result = await baseQuery(args, api, extraOptions);

  // If we get a 401, try to refresh the token
  if (result.error && result.error.status === 401) {
    const session = await getSession();
    
    if (session?.refreshToken) {
      // Try to get a new token
      const refreshResult = await fetch(`${API_BASE_URL}/auth/refresh`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ refresh_token: session.refreshToken }),
      });

      if (refreshResult.ok) {
        const data = await refreshResult.json();
        // The session will be updated automatically by NextAuth
        // Retry the original query
        result = await baseQuery(args, api, extraOptions);
      } else {
        // Refresh failed - redirect to login
        if (typeof window !== 'undefined') {
          window.location.href = '/auth/login';
        }
      }
    } else {
      // No refresh token - redirect to login
      if (typeof window !== 'undefined') {
        window.location.href = '/auth/login';
      }
    }
  }

  return result;
};

// Create the base API
export const baseApi = createApi({
  reducerPath: 'api',
  baseQuery: baseQueryWithReauth,
  tagTypes: [
    'User',
    'Product',
    'Order',
    'Cart',
    'Address',
    'Review',
    'Payment',
    'Shipment',
    'Client',
    'Role',
    'Permission',
    'Category',
    'Inventory',
    'Wishlist',
    'FulfillmentCenter',
    'Marketing',
    'Audit',
  ],
  endpoints: () => ({}),
});
