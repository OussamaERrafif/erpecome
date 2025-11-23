import { baseApi } from './baseApi';
import type { Address } from '@/lib/types/api';

interface CreateAddressRequest {
  address_type: 'shipping' | 'billing';
  street_address: string;
  city: string;
  state?: string;
  postal_code: string;
  country: string;
  is_default?: boolean;
}

export const addressesApi = baseApi.injectEndpoints({
  endpoints: (builder) => ({
    // Get all addresses for current user
    getAddresses: builder.query<Address[], void>({
      query: () => '/addresses',
      providesTags: (result) =>
        result
          ? [
              ...result.map(({ id }) => ({ type: 'Address' as const, id })),
              { type: 'Address', id: 'LIST' },
            ]
          : [{ type: 'Address', id: 'LIST' }],
    }),

    // Get single address
    getAddress: builder.query<Address, number>({
      query: (id) => `/addresses/${id}`,
      providesTags: (result, error, id) => [{ type: 'Address', id }],
    }),

    // Create address
    createAddress: builder.mutation<Address, CreateAddressRequest>({
      query: (address) => ({
        url: '/addresses',
        method: 'POST',
        body: address,
      }),
      invalidatesTags: [{ type: 'Address', id: 'LIST' }],
    }),

    // Update address
    updateAddress: builder.mutation<Address, { id: number; data: Partial<CreateAddressRequest> }>({
      query: ({ id, data }) => ({
        url: `/addresses/${id}`,
        method: 'PUT',
        body: data,
      }),
      invalidatesTags: (result, error, { id }) => [
        { type: 'Address', id },
        { type: 'Address', id: 'LIST' },
      ],
    }),

    // Delete address
    deleteAddress: builder.mutation<void, number>({
      query: (id) => ({
        url: `/addresses/${id}`,
        method: 'DELETE',
      }),
      invalidatesTags: (result, error, id) => [
        { type: 'Address', id },
        { type: 'Address', id: 'LIST' },
      ],
    }),

    // Set default address
    setDefaultAddress: builder.mutation<Address, { id: number; address_type: 'shipping' | 'billing' }>({
      query: ({ id, address_type }) => ({
        url: `/addresses/${id}/set-default`,
        method: 'POST',
        body: { address_type },
      }),
      invalidatesTags: [{ type: 'Address', id: 'LIST' }],
    }),
  }),
});

export const {
  useGetAddressesQuery,
  useGetAddressQuery,
  useCreateAddressMutation,
  useUpdateAddressMutation,
  useDeleteAddressMutation,
  useSetDefaultAddressMutation,
} = addressesApi;
