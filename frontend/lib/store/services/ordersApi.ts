import { baseApi } from './baseApi';
import type { 
  Order, 
  CreateOrderRequest,
  PaginatedResponse,
  PaginationParams 
} from '@/lib/types/api';

export const ordersApi = baseApi.injectEndpoints({
  endpoints: (builder) => ({
    // Get all orders
    getOrders: builder.query<PaginatedResponse<Order>, PaginationParams>({
      query: ({ skip = 0, limit = 20 }) => ({
        url: '/orders',
        params: { skip, limit },
      }),
      providesTags: (result) =>
        result
          ? [
              ...result.items.map(({ id }) => ({ type: 'Order' as const, id })),
              { type: 'Order', id: 'LIST' },
            ]
          : [{ type: 'Order', id: 'LIST' }],
    }),

    // Get single order
    getOrder: builder.query<Order, number>({
      query: (id) => `/orders/${id}`,
      providesTags: (result, error, id) => [{ type: 'Order', id }],
    }),

    // Get user orders
    getUserOrders: builder.query<PaginatedResponse<Order>, PaginationParams>({
      query: ({ skip = 0, limit = 20 }) => ({
        url: '/orders/me',
        params: { skip, limit },
      }),
      providesTags: (result) =>
        result
          ? [
              ...result.items.map(({ id }) => ({ type: 'Order' as const, id })),
              { type: 'Order', id: 'USER_LIST' },
            ]
          : [{ type: 'Order', id: 'USER_LIST' }],
    }),

    // Create order
    createOrder: builder.mutation<Order, CreateOrderRequest>({
      query: (orderData) => ({
        url: '/orders',
        method: 'POST',
        body: orderData,
      }),
      invalidatesTags: [
        { type: 'Order', id: 'LIST' },
        { type: 'Order', id: 'USER_LIST' },
        { type: 'Cart', id: 'CURRENT' },
      ],
    }),

    // Update order status
    updateOrderStatus: builder.mutation<Order, { id: number; status: string }>({
      query: ({ id, status }) => ({
        url: `/orders/${id}/status`,
        method: 'PATCH',
        body: { status },
      }),
      invalidatesTags: (result, error, { id }) => [
        { type: 'Order', id },
        { type: 'Order', id: 'LIST' },
      ],
    }),

    // Cancel order
    cancelOrder: builder.mutation<Order, number>({
      query: (id) => ({
        url: `/orders/${id}/cancel`,
        method: 'POST',
      }),
      invalidatesTags: (result, error, id) => [
        { type: 'Order', id },
        { type: 'Order', id: 'LIST' },
      ],
    }),
  }),
});

export const {
  useGetOrdersQuery,
  useGetOrderQuery,
  useGetUserOrdersQuery,
  useCreateOrderMutation,
  useUpdateOrderStatusMutation,
  useCancelOrderMutation,
} = ordersApi;
