/**
 * RTK Query Usage Examples
 * 
 * This file demonstrates how to use the auto-generated RTK Query hooks
 * from the FastAPI OpenAPI schema.
 */

'use client';

import {
  // Health endpoints
  useHealthCheckApiV1HealthGetQuery,
  
  // Product endpoints
  useGetProductsApiV1ProductsGetQuery,
  useGetProductApiV1ProductsProductIdGetQuery,
  useCreateProductApiV1ProductsPostMutation,
  useUpdateProductApiV1ProductsProductIdPutMutation,
  useDeleteProductApiV1ProductsProductIdDeleteMutation,
  
  // User endpoints
  useGetUsersApiV1UsersGetQuery,
  useGetUserApiV1UsersUserIdGetQuery,
  useCreateUserApiV1UsersPostMutation,
  
  // Order endpoints
  useGetOrdersApiV1OrdersGetQuery,
  useGetOrderApiV1OrdersOrderIdGetQuery,
  useCreateOrderApiV1OrdersPostMutation,
  
  // Cart endpoints
  useGetCartApiV1CartGetQuery,
  useAddToCartApiV1CartItemsPostMutation,
  useUpdateCartItemApiV1CartItemsItemIdPutMutation,
  useRemoveFromCartApiV1CartItemsItemIdDeleteMutation,
  
  // Review endpoints
  useGetProductReviewsApiV1ProductsProductIdReviewsGetQuery,
  useCreateReviewApiV1ReviewsPostMutation,
  
  // Address endpoints
  useGetAddressesApiV1AddressesGetQuery,
  useCreateAddressApiV1AddressesPostMutation,
} from '@/lib/store/services/generatedApi';

// ====================
// EXAMPLE 1: Fetching Data (Query)
// ====================

export function ProductsList() {
  // Fetch products with pagination
  const { data, isLoading, error, refetch } = useGetProductsApiV1ProductsGetQuery({
    skip: 0,
    limit: 20,
  });

  if (isLoading) return <div>Loading products...</div>;
  if (error) return <div>Error loading products</div>;

  return (
    <div>
      <button onClick={() => refetch()}>Refresh</button>
      {data?.items?.map((product) => (
        <div key={product.id}>
          <h3>{product.name}</h3>
          <p>${product.price}</p>
        </div>
      ))}
    </div>
  );
}

// ====================
// EXAMPLE 2: Mutating Data (Mutation)
// ====================

export function CreateProductForm() {
  const [createProduct, { isLoading, error }] = useCreateProductApiV1ProductsPostMutation();

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const formData = new FormData(e.currentTarget);

    try {
      const result = await createProduct({
        body: {
          name: formData.get('name') as string,
          price: Number(formData.get('price')),
          stock_quantity: Number(formData.get('stock')),
          sku: formData.get('sku') as string,
          description: formData.get('description') as string,
        },
      }).unwrap();

      console.log('Product created:', result);
      // Automatically invalidates and refetches product list!
    } catch (err) {
      console.error('Failed to create product:', err);
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      <input name="name" placeholder="Product Name" required />
      <input name="price" type="number" placeholder="Price" required />
      <input name="stock" type="number" placeholder="Stock" required />
      <input name="sku" placeholder="SKU" required />
      <textarea name="description" placeholder="Description" />
      <button type="submit" disabled={isLoading}>
        {isLoading ? 'Creating...' : 'Create Product'}
      </button>
      {error && <div>Error: {JSON.stringify(error)}</div>}
    </form>
  );
}

// ====================
// EXAMPLE 3: Cart Management
// ====================

export function ShoppingCart() {
  const { data: cart, isLoading } = useGetCartApiV1CartGetQuery();
  const [addToCart] = useAddToCartApiV1CartItemsPostMutation();
  const [updateItem] = useUpdateCartItemApiV1CartItemsItemIdPutMutation();
  const [removeItem] = useRemoveFromCartApiV1CartItemsItemIdDeleteMutation();

  const handleAddToCart = async (productId: number, quantity: number) => {
    try {
      await addToCart({
        body: { product_id: productId, quantity },
      }).unwrap();
    } catch (err) {
      console.error('Failed to add to cart:', err);
    }
  };

  const handleUpdateQuantity = async (itemId: number, quantity: number) => {
    try {
      await updateItem({
        itemId,
        body: { quantity },
      }).unwrap();
    } catch (err) {
      console.error('Failed to update cart item:', err);
    }
  };

  const handleRemove = async (itemId: number) => {
    try {
      await removeItem({ itemId }).unwrap();
    } catch (err) {
      console.error('Failed to remove item:', err);
    }
  };

  if (isLoading) return <div>Loading cart...</div>;

  return (
    <div>
      <h2>Shopping Cart</h2>
      {cart?.items?.map((item) => (
        <div key={item.id}>
          <p>{item.product?.name}</p>
          <input
            type="number"
            value={item.quantity}
            onChange={(e) => handleUpdateQuantity(item.id, Number(e.target.value))}
          />
          <button onClick={() => handleRemove(item.id)}>Remove</button>
        </div>
      ))}
    </div>
  );
}

// ====================
// EXAMPLE 4: Dependent Queries
// ====================

export function ProductDetails({ productId }: { productId: number }) {
  // Fetch product details
  const { data: product } = useGetProductApiV1ProductsProductIdGetQuery({
    productId,
  });

  // Fetch reviews for this product (dependent on productId)
  const { data: reviews } = useGetProductReviewsApiV1ProductsProductIdReviewsGetQuery({
    productId,
    skip: 0,
    limit: 10,
  });

  return (
    <div>
      <h1>{product?.name}</h1>
      <p>{product?.description}</p>
      <p>${product?.price}</p>

      <h2>Reviews</h2>
      {reviews?.items?.map((review) => (
        <div key={review.id}>
          <p>Rating: {review.rating}/5</p>
          <p>{review.comment}</p>
        </div>
      ))}
    </div>
  );
}

// ====================
// EXAMPLE 5: Optimistic Updates
// ====================

export function OptimisticCartUpdate() {
  const [updateItem] = useUpdateCartItemApiV1CartItemsItemIdPutMutation();

  const handleOptimisticUpdate = async (itemId: number, newQuantity: number) => {
    try {
      await updateItem({
        itemId,
        body: { quantity: newQuantity },
      }).unwrap();
      
      // The UI updates automatically before the server responds
      // If the request fails, RTK Query rolls back the change
    } catch (err) {
      console.error('Update failed:', err);
    }
  };

  return <div>Cart with optimistic updates</div>;
}

// ====================
// EXAMPLE 6: Conditional Fetching
// ====================

export function ConditionalFetch({ userId }: { userId?: number }) {
  // Only fetch if userId is provided
  const { data: user } = useGetUserApiV1UsersUserIdGetQuery(
    { userId: userId! },
    { skip: !userId } // Skip the query if userId is undefined
  );

  return <div>{user ? user.username : 'No user selected'}</div>;
}

// ====================
// EXAMPLE 7: Polling for Real-time Data
// ====================

export function OrderTracking({ orderId }: { orderId: number }) {
  // Poll for order updates every 5 seconds
  const { data: order } = useGetOrderApiV1OrdersOrderIdGetQuery(
    { orderId },
    { pollingInterval: 5000 }
  );

  return (
    <div>
      <h2>Order #{order?.id}</h2>
      <p>Status: {order?.status}</p>
      <p>Total: ${order?.total_amount}</p>
    </div>
  );
}

// ====================
// EXAMPLE 8: Health Check
// ====================

export function HealthCheck() {
  const { data, isLoading, error } = useHealthCheckApiV1HealthGetQuery();

  if (isLoading) return <div>Checking health...</div>;
  if (error) return <div>API is down</div>;

  return (
    <div>
      API Status: {data?.status === 'healthy' ? '✅' : '❌'}
    </div>
  );
}
