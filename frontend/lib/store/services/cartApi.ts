import { baseApi } from './baseApi';
import type { Cart, CartItem } from '@/lib/types/api';

export const cartApi = baseApi.injectEndpoints({
  endpoints: (builder) => ({
    // Get current user's cart
    getCart: builder.query<Cart, void>({
      query: () => '/cart',
      providesTags: [{ type: 'Cart', id: 'CURRENT' }],
    }),

    // Add item to cart
    addToCart: builder.mutation<CartItem, { product_id: number; quantity: number }>({
      query: (item) => ({
        url: '/cart/items',
        method: 'POST',
        body: item,
      }),
      invalidatesTags: [{ type: 'Cart', id: 'CURRENT' }],
    }),

    // Update cart item quantity
    updateCartItem: builder.mutation<CartItem, { item_id: number; quantity: number }>({
      query: ({ item_id, quantity }) => ({
        url: `/cart/items/${item_id}`,
        method: 'PUT',
        body: { quantity },
      }),
      invalidatesTags: [{ type: 'Cart', id: 'CURRENT' }],
    }),

    // Remove item from cart
    removeFromCart: builder.mutation<void, number>({
      query: (item_id) => ({
        url: `/cart/items/${item_id}`,
        method: 'DELETE',
      }),
      invalidatesTags: [{ type: 'Cart', id: 'CURRENT' }],
    }),

    // Clear cart
    clearCart: builder.mutation<void, void>({
      query: () => ({
        url: '/cart/clear',
        method: 'POST',
      }),
      invalidatesTags: [{ type: 'Cart', id: 'CURRENT' }],
    }),
  }),
});

export const {
  useGetCartQuery,
  useAddToCartMutation,
  useUpdateCartItemMutation,
  useRemoveFromCartMutation,
  useClearCartMutation,
} = cartApi;
