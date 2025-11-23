import { baseApi } from './baseApi';
import type { Review, PaginatedResponse, PaginationParams } from '@/lib/types/api';

interface CreateReviewRequest {
  product_id: number;
  rating: number;
  title?: string;
  comment?: string;
}

export const reviewsApi = baseApi.injectEndpoints({
  endpoints: (builder) => ({
    // Get reviews for a product
    getProductReviews: builder.query<
      PaginatedResponse<Review>,
      { productId: number } & PaginationParams
    >({
      query: ({ productId, skip = 0, limit = 20 }) => ({
        url: `/products/${productId}/reviews`,
        params: { skip, limit },
      }),
      providesTags: (result, error, { productId }) =>
        result
          ? [
              ...result.items.map(({ id }) => ({ type: 'Review' as const, id })),
              { type: 'Review', id: `PRODUCT_${productId}` },
            ]
          : [{ type: 'Review', id: `PRODUCT_${productId}` }],
    }),

    // Get single review
    getReview: builder.query<Review, number>({
      query: (id) => `/reviews/${id}`,
      providesTags: (result, error, id) => [{ type: 'Review', id }],
    }),

    // Create review
    createReview: builder.mutation<Review, CreateReviewRequest>({
      query: (review) => ({
        url: '/reviews',
        method: 'POST',
        body: review,
      }),
      invalidatesTags: (result, error, { product_id }) => [
        { type: 'Review', id: `PRODUCT_${product_id}` },
        { type: 'Product', id: product_id },
      ],
    }),

    // Update review
    updateReview: builder.mutation<Review, { id: number; data: Partial<Review> }>({
      query: ({ id, data }) => ({
        url: `/reviews/${id}`,
        method: 'PUT',
        body: data,
      }),
      invalidatesTags: (result, error, { id }) => [{ type: 'Review', id }],
    }),

    // Delete review
    deleteReview: builder.mutation<void, number>({
      query: (id) => ({
        url: `/reviews/${id}`,
        method: 'DELETE',
      }),
      invalidatesTags: (result, error, id) => [{ type: 'Review', id }],
    }),
  }),
});

export const {
  useGetProductReviewsQuery,
  useGetReviewQuery,
  useCreateReviewMutation,
  useUpdateReviewMutation,
  useDeleteReviewMutation,
} = reviewsApi;
