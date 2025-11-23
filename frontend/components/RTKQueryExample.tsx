'use client';

/**
 * Simple example component demonstrating RTK Query usage with shadcn/ui
 * Copy this to your pages to get started quickly
 */

import { useState } from 'react';
import {
  useReadProductsApiV1ProductsGetQuery,
  useReadProductApiV1ProductsProductIdGetQuery,
  useHealthCheckApiV1HealthGetQuery,
} from '@/lib/store/services/generatedApi';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Skeleton } from '@/components/ui/skeleton';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Separator } from '@/components/ui/separator';
import { RefreshCw, CheckCircle2, XCircle, Package } from 'lucide-react';

export default function RTKQueryExample() {
  const [selectedProductId, setSelectedProductId] = useState<number | null>(null);

  // Health check
  const { data: health } = useHealthCheckApiV1HealthGetQuery();

  // Get products list
  const {
    data: products,
    isLoading: productsLoading,
    error: productsError,
    refetch: refetchProducts,
  } = useReadProductsApiV1ProductsGetQuery({
    skip: 0,
    limit: 10,
  });

  // Get single product (conditional)
  const { data: selectedProduct } = useReadProductApiV1ProductsProductIdGetQuery(
    { productId: String(selectedProductId) },
    { skip: !selectedProductId }
  );

  return (
    <div className="container mx-auto p-8 max-w-6xl">
      <div className="mb-8">
        <h1 className="text-4xl font-bold tracking-tight mb-2">RTK Query Example</h1>
        <p className="text-muted-foreground">
          Demonstrating auto-generated API integration with shadcn/ui components
        </p>
      </div>

      {/* Health Status */}
      <Card className="mb-8">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            {health?.status === 'healthy' ? (
              <CheckCircle2 className="h-5 w-5 text-green-500" />
            ) : (
              <XCircle className="h-5 w-5 text-red-500" />
            )}
            API Health Status
          </CardTitle>
          <CardDescription>Backend connection status</CardDescription>
        </CardHeader>
        <CardContent>
          <Badge variant={health?.status === 'healthy' ? 'default' : 'destructive'}>
            {health?.status || 'Unknown'}
          </Badge>
        </CardContent>
      </Card>

      {/* Products List */}
      <Card className="mb-8">
        <CardHeader>
          <div className="flex justify-between items-center">
            <div>
              <CardTitle className="flex items-center gap-2">
                <Package className="h-5 w-5" />
                Products
              </CardTitle>
              <CardDescription>Browse all available products</CardDescription>
            </div>
            <Button
              onClick={() => refetchProducts()}
              variant="outline"
              size="sm"
              disabled={productsLoading}
            >
              <RefreshCw className={`h-4 w-4 mr-2 ${productsLoading ? 'animate-spin' : ''}`} />
              Refresh
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          {productsLoading && (
            <div className="space-y-4">
              {[...Array(3)].map((_, i) => (
                <div key={i} className="space-y-2">
                  <Skeleton className="h-4 w-3/4" />
                  <Skeleton className="h-3 w-full" />
                  <Skeleton className="h-3 w-1/2" />
                </div>
              ))}
            </div>
          )}

          {productsError && (
            <Alert variant="destructive">
              <XCircle className="h-4 w-4" />
              <AlertDescription>
                Failed to load products. Please try again later.
              </AlertDescription>
            </Alert>
          )}

          {products && products.length > 0 && (
            <div className="grid gap-4">
              {products.map((product: any) => (
                <Card
                  key={product.id}
                  onClick={() => setSelectedProductId(product.id)}
                  className="cursor-pointer transition-all hover:shadow-md hover:border-primary"
                >
                  <CardContent className="p-6">
                    <div className="flex justify-between items-start mb-2">
                      <h3 className="font-semibold text-lg">{product.name}</h3>
                      <Badge variant="secondary">{product.sku}</Badge>
                    </div>
                    {product.description && (
                      <p className="text-muted-foreground text-sm mb-3">
                        {product.description}
                      </p>
                    )}
                    <div className="flex justify-between items-center">
                      <span className="font-bold text-xl">${product.price}</span>
                      <div className="flex items-center gap-4 text-sm">
                        <span className="text-muted-foreground">
                          Stock: <span className="font-medium">{product.inventory_quantity || 0}</span>
                        </span>
                        <Badge variant={product.is_active ? 'default' : 'secondary'}>
                          {product.is_active ? 'Active' : 'Inactive'}
                        </Badge>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}

          {products?.length === 0 && (
            <Alert>
              <AlertDescription>
                No products found. Add some products to get started.
              </AlertDescription>
            </Alert>
          )}
        </CardContent>
      </Card>

      {/* Selected Product Details */}
      {selectedProduct && (
        <Card className="mb-8 border-primary">
          <CardHeader>
            <div className="flex justify-between items-start">
              <div>
                <CardTitle>Selected Product Details</CardTitle>
                <CardDescription>Product ID: {selectedProduct.id}</CardDescription>
              </div>
              <Button
                onClick={() => setSelectedProductId(null)}
                variant="ghost"
                size="sm"
              >
                Clear Selection
              </Button>
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="text-sm font-medium text-muted-foreground">Name</label>
                <p className="text-lg font-semibold">{selectedProduct.name}</p>
              </div>
              <div>
                <label className="text-sm font-medium text-muted-foreground">SKU</label>
                <p className="text-lg font-semibold">{selectedProduct.sku}</p>
              </div>
            </div>

            <Separator />

            <div className="grid grid-cols-3 gap-4">
              <div>
                <label className="text-sm font-medium text-muted-foreground">Price</label>
                <p className="text-2xl font-bold text-primary">${selectedProduct.price}</p>
              </div>
              <div>
                <label className="text-sm font-medium text-muted-foreground">Stock</label>
                <p className="text-2xl font-bold">{selectedProduct.inventory_quantity || 0}</p>
              </div>
              <div>
                <label className="text-sm font-medium text-muted-foreground">Status</label>
                <div className="mt-2">
                  <Badge variant={selectedProduct.is_active ? 'default' : 'secondary'}>
                    {selectedProduct.is_active ? 'Active' : 'Inactive'}
                  </Badge>
                </div>
              </div>
            </div>

            {selectedProduct.description && (
              <>
                <Separator />
                <div>
                  <label className="text-sm font-medium text-muted-foreground">Description</label>
                  <p className="mt-2 text-sm">{selectedProduct.description}</p>
                </div>
              </>
            )}

            {selectedProduct.brand && (
              <div>
                <label className="text-sm font-medium text-muted-foreground">Brand</label>
                <p className="mt-1">{selectedProduct.brand}</p>
              </div>
            )}

            {selectedProduct.weight && (
              <>
                <Separator />
                <div>
                  <label className="text-sm font-medium text-muted-foreground">Weight</label>
                  <p className="mt-1">{selectedProduct.weight} {selectedProduct.weight_unit}</p>
                </div>
              </>
            )}
          </CardContent>
        </Card>
      )}

      {/* Products Count Info */}
      {products && products.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Products Information</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 gap-4 text-center">
              <div>
                <p className="text-sm text-muted-foreground">Total Products</p>
                <p className="text-2xl font-bold">{products.length}</p>
              </div>
              <div>
                <p className="text-sm text-muted-foreground">Showing</p>
                <p className="text-2xl font-bold">{products.length}</p>
              </div>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
