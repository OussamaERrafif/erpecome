'use client';


import { useState } from 'react';
import { Plus, Download, Edit, Trash2 } from 'lucide-react';
import { DataTable } from '@/components/admin/data-table';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from '@/components/ui/alert-dialog';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { useToast } from '@/hooks/use-toast';
import {
  useReadProductsApiV1ProductsGetQuery,
  useCreateProductApiV1ProductsPostMutation,
  useUpdateProductApiV1ProductsProductIdPutMutation,
  useDeleteProductApiV1ProductsProductIdDeleteMutation,
  useBulkDeleteProductsApiV1ProductsBulkDeleteMutation,
  Product,
  ProductCreate,
  ProductUpdate,
} from '@/lib/store/services/generatedApi';
import { Skeleton } from '@/components/ui/skeleton';

export default function ProductsPage() {
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [selectedRows, setSelectedRows] = useState<Product[]>([]);
  const [createModalOpen, setCreateModalOpen] = useState(false);
  const [updateModalOpen, setUpdateModalOpen] = useState(false);
  const [deleteModalOpen, setDeleteModalOpen] = useState(false);
  const [bulkDeleteModalOpen, setBulkDeleteModalOpen] = useState(false);
  const [selectedProduct, setSelectedProduct] = useState<Product | null>(null);
  const [formData, setFormData] = useState<Partial<ProductCreate>>({
    name: '',
    sku: '',
    price: '',
    inventory_quantity: undefined,
    is_active: true,
    description: '',
    slug: '',
    category_id: '',
  });
  const { toast } = useToast();
  const { data: products, isLoading } = useReadProductsApiV1ProductsGetQuery({ limit: 100 });
  const [createProduct, { isLoading: isCreating }] = useCreateProductApiV1ProductsPostMutation();
  const [updateProduct, { isLoading: isUpdating }] = useUpdateProductApiV1ProductsProductIdPutMutation();
  const [deleteProduct, { isLoading: isDeleting }] = useDeleteProductApiV1ProductsProductIdDeleteMutation();
  const [bulkDeleteProducts, { isLoading: isBulkDeleting }] = useBulkDeleteProductsApiV1ProductsBulkDeleteMutation();

  const filteredProducts = (products || []).filter((product: any) => {
    const matchesSearch =
      product.name?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      product.sku?.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesStatus = statusFilter === 'all' || (statusFilter === 'active' ? product.is_active : !product.is_active);
    return matchesSearch && matchesStatus;
  });

  const columns = [
    {
      key: 'name',
      label: 'Product Name',
      sortable: true,
    },
    {
      key: 'sku',
      label: 'SKU',
      sortable: true,
    },
    {
      key: 'price',
      label: 'Price',
      sortable: true,
      render: (value: string) => `$${Number(value).toLocaleString()}`,
    },
    {
      key: 'inventory_quantity',
      label: 'Stock',
      sortable: true,
      render: (value: number) => value ?? 0,
    },
    {
      key: 'is_active',
      label: 'Status',
      sortable: true,
      render: (value: boolean) => (
        <span
          className={`px-2 py-1 rounded text-sm font-medium ${
            value ? 'bg-green-100 text-green-700' : 'bg-slate-100 text-slate-700'
          }`}
        >
          {value ? 'Active' : 'Inactive'}
        </span>
      ),
    },
    {
      key: 'created_at',
      label: 'Date Added',
      sortable: true,
      render: (value: string) => new Date(value).toLocaleDateString(),
    },
  ];

  // Handlers
  const handleCreate = async () => {
    try {
      // Only use fields defined in ProductCreate
      const payload: ProductCreate = {
        name: formData.name || '',
        slug: formData.slug || (formData.name ? formData.name.toLowerCase().replace(/\s+/g, '-') : ''),
        sku: formData.sku || '',
        price: formData.price !== undefined && formData.price !== '' ? Number(formData.price) : 0,
        category_id: formData.category_id || 'default',
        description: formData.description ?? undefined,
        short_description: undefined,
        compare_at_price: undefined,
        cost_price: undefined,
        track_inventory: undefined,
        inventory_quantity: formData.inventory_quantity !== undefined && formData.inventory_quantity !== '' ? Number(formData.inventory_quantity) : 0,
        low_stock_threshold: undefined,
        weight: undefined,
        weight_unit: undefined,
        requires_shipping: undefined,
        is_active: formData.is_active,
        is_featured: undefined,
        tags: undefined,
        product_metadata: undefined,
        seo_title: undefined,
        seo_description: undefined,
        brand: undefined,
      };
      await createProduct({ productCreate: payload }).unwrap();
      toast({ title: 'Success', description: 'Product created successfully' });
      setCreateModalOpen(false);
      resetForm();
    } catch (error: any) {
      toast({
        title: 'Error',
        description: error?.data?.detail || 'Failed to create product',
        variant: 'destructive',
      });
    }
  };

  const handleUpdate = async () => {
    if (!selectedProduct) return;
    try {
      // Only use fields defined in ProductUpdate
      const payload: ProductUpdate = {
        name: formData.name ?? undefined,
        description: formData.description ?? undefined,
        short_description: undefined,
        price: formData.price !== undefined && formData.price !== '' ? Number(formData.price) : undefined,
        compare_at_price: undefined,
        inventory_quantity: formData.inventory_quantity !== undefined && formData.inventory_quantity !== '' ? Number(formData.inventory_quantity) : undefined,
        is_active: formData.is_active,
        is_featured: undefined,
      };
      await updateProduct({
        productId: selectedProduct.id,
        productUpdate: payload,
      }).unwrap();
      toast({ title: 'Success', description: 'Product updated successfully' });
      setUpdateModalOpen(false);
      setSelectedProduct(null);
      resetForm();
    } catch (error: any) {
      toast({
        title: 'Error',
        description: error?.data?.detail || 'Failed to update product',
        variant: 'destructive',
      });
    }
  };

  const handleDelete = async () => {
    if (!selectedProduct) return;
    try {
      await deleteProduct({ productId: selectedProduct.id }).unwrap();
      toast({ title: 'Success', description: 'Product deleted successfully' });
      setDeleteModalOpen(false);
      setSelectedProduct(null);
    } catch (error: any) {
      toast({
        title: 'Error',
        description: error?.data?.detail || 'Failed to delete product',
        variant: 'destructive',
      });
    }
  };

  const handleBulkDelete = async () => {
    if (selectedRows.length === 0) return;
    try {
      const ids = selectedRows.map(row => row.id);
      await bulkDeleteProducts({ ids }).unwrap();
      toast({
        title: 'Success',
        description: `${selectedRows.length} products deleted successfully`,
      });
      setBulkDeleteModalOpen(false);
      setSelectedRows([]);
    } catch (error: any) {
      toast({
        title: 'Error',
        description: error?.data?.detail || 'Failed to delete products',
        variant: 'destructive',
      });
    }
  };

  const resetForm = () => {
    setFormData({
      name: '',
      sku: '',
      price: '',
      inventory_quantity: '',
      is_active: true,
      description: '',
    });
  };

  const openUpdateModal = (product: any) => {
    setSelectedProduct(product);
    setFormData({
      name: product.name,
      sku: product.sku,
      price: product.price?.toString() ?? '',
      inventory_quantity: product.inventory_quantity?.toString() ?? '',
      is_active: product.is_active,
      description: product.description || '',
    });
    setUpdateModalOpen(true);
  };

  const openDeleteModal = (product: any) => {
    setSelectedProduct(product);
    setDeleteModalOpen(true);
  };

  return (
    <main className="ml-64 pt-20 px-6 pb-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold text-slate-900">Products</h1>
            <p className="text-slate-600 mt-1">View and manage all products</p>
          </div>
          <div className="flex gap-3">
            {selectedRows.length > 0 && (
              <Button
                variant="destructive"
                className="gap-2"
                onClick={() => setBulkDeleteModalOpen(true)}
              >
                <Trash2 size={18} />
                Delete {selectedRows.length} Selected
              </Button>
            )}
            <Button variant="outline" className="gap-2">
              <Download size={18} />
              Export
            </Button>
            <Button
              className="gap-2 bg-slate-900 hover:bg-slate-800"
              onClick={() => setCreateModalOpen(true)}
            >
              <Plus size={18} />
              New Product
            </Button>
          </div>
        </div>

        {/* Filters */}
        <Card className="p-4 mb-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Input
              placeholder="Search products..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="border-slate-200"
            />
            <Select value={statusFilter} onValueChange={setStatusFilter}>
              <SelectTrigger className="border-slate-200">
                <SelectValue placeholder="Filter by status" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Status</SelectItem>
                <SelectItem value="active">Active</SelectItem>
                <SelectItem value="inactive">Inactive</SelectItem>
              </SelectContent>
            </Select>
            <Button
              variant="outline"
              onClick={() => {
                setSearchTerm('');
                setStatusFilter('all');
              }}
            >
              Reset Filters
            </Button>
          </div>
        </Card>

        {/* Data Table */}
        {isLoading ? (
          <Skeleton className="h-96 w-full rounded-xl" />
        ) : (
          <DataTable
            columns={columns}
            data={filteredProducts}
            onSelectionChange={setSelectedRows}
            actions={[
              {
                label: 'Edit',
                action: (row) => openUpdateModal(row),
                icon: Edit,
              },
              {
                label: 'Delete',
                action: (row) => openDeleteModal(row),
                icon: Trash2,
                variant: 'destructive',
              },
            ]}
          />
        )}

        {/* Create Product Modal */}
        <Dialog open={createModalOpen} onOpenChange={setCreateModalOpen}>
          <DialogContent className="max-w-2xl">
            <DialogHeader>
              <DialogTitle>Create New Product</DialogTitle>
              <DialogDescription>Add a new product to the system</DialogDescription>
            </DialogHeader>
            <div className="grid gap-4 py-4">
              <div className="grid gap-2">
                <Label htmlFor="name">Product Name *</Label>
                <Input
                  id="name"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  placeholder="Enter product name"
                />
              </div>
              <div className="grid gap-2">
                <Label htmlFor="sku">SKU *</Label>
                <Input
                  id="sku"
                  value={formData.sku}
                  onChange={(e) => setFormData({ ...formData, sku: e.target.value })}
                  placeholder="Enter SKU"
                />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div className="grid gap-2">
                  <Label htmlFor="price">Price *</Label>
                  <Input
                    id="price"
                    type="number"
                    step="0.01"
                    value={formData.price}
                    onChange={(e) => setFormData({ ...formData, price: e.target.value })}
                    placeholder="0.00"
                  />
                </div>
                <div className="grid gap-2">
                  <Label htmlFor="inventory_quantity">Stock *</Label>
                  <Input
                    id="inventory_quantity"
                    type="number"
                    value={formData.inventory_quantity}
                    onChange={(e) => setFormData({ ...formData, inventory_quantity: e.target.value })}
                    placeholder="0"
                  />
                </div>
              </div>
              <div className="grid gap-2">
                <Label htmlFor="is_active">Status</Label>
                <Select
                  value={formData.is_active ? 'active' : 'inactive'}
                  onValueChange={(value) => setFormData({ ...formData, is_active: value === 'active' })}
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="active">Active</SelectItem>
                    <SelectItem value="inactive">Inactive</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div className="grid gap-2">
                <Label htmlFor="description">Description</Label>
                <Textarea
                  id="description"
                  value={formData.description}
                  onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                  placeholder="Optional description"
                  rows={3}
                />
              </div>
            </div>
            <DialogFooter>
              <Button
                variant="outline"
                onClick={() => {
                  setCreateModalOpen(false);
                  resetForm();
                }}
              >
                Cancel
              </Button>
              <Button onClick={handleCreate} disabled={isCreating}>
                {isCreating ? 'Creating...' : 'Create Product'}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>

        {/* Update Product Modal */}
        <Dialog open={updateModalOpen} onOpenChange={setUpdateModalOpen}>
          <DialogContent className="max-w-2xl">
            <DialogHeader>
              <DialogTitle>Update Product</DialogTitle>
              <DialogDescription>Update product {selectedProduct?.name}</DialogDescription>
            </DialogHeader>
            <div className="grid gap-4 py-4">
              <div className="grid gap-2">
                <Label htmlFor="update_name">Product Name *</Label>
                <Input
                  id="update_name"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  placeholder="Enter product name"
                />
              </div>
              <div className="grid gap-2">
                <Label htmlFor="update_sku">SKU *</Label>
                <Input
                  id="update_sku"
                  value={formData.sku}
                  onChange={(e) => setFormData({ ...formData, sku: e.target.value })}
                  placeholder="Enter SKU"
                />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div className="grid gap-2">
                  <Label htmlFor="update_price">Price *</Label>
                  <Input
                    id="update_price"
                    type="number"
                    step="0.01"
                    value={formData.price}
                    onChange={(e) => setFormData({ ...formData, price: e.target.value })}
                    placeholder="0.00"
                  />
                </div>
                <div className="grid gap-2">
                  <Label htmlFor="update_inventory_quantity">Stock *</Label>
                  <Input
                    id="update_inventory_quantity"
                    type="number"
                    value={formData.inventory_quantity}
                    onChange={(e) => setFormData({ ...formData, inventory_quantity: e.target.value })}
                    placeholder="0"
                  />
                </div>
              </div>
              <div className="grid gap-2">
                <Label htmlFor="update_is_active">Status</Label>
                <Select
                  value={formData.is_active ? 'active' : 'inactive'}
                  onValueChange={(value) => setFormData({ ...formData, is_active: value === 'active' })}
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="active">Active</SelectItem>
                    <SelectItem value="inactive">Inactive</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div className="grid gap-2">
                <Label htmlFor="update_description">Description</Label>
                <Textarea
                  id="update_description"
                  value={formData.description}
                  onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                  placeholder="Optional description"
                  rows={3}
                />
              </div>
            </div>
            <DialogFooter>
              <Button
                variant="outline"
                onClick={() => {
                  setUpdateModalOpen(false);
                  setSelectedProduct(null);
                  resetForm();
                }}
              >
                Cancel
              </Button>
              <Button onClick={handleUpdate} disabled={isUpdating}>
                {isUpdating ? 'Updating...' : 'Update Product'}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>

        {/* Delete Product Modal */}
        <AlertDialog open={deleteModalOpen} onOpenChange={setDeleteModalOpen}>
          <AlertDialogContent>
            <AlertDialogHeader>
              <AlertDialogTitle>Are you sure?</AlertDialogTitle>
              <AlertDialogDescription>
                This will permanently delete product{' '}
                <strong>{selectedProduct?.name}</strong>. This action cannot be undone.
              </AlertDialogDescription>
            </AlertDialogHeader>
            <AlertDialogFooter>
              <AlertDialogCancel
                onClick={() => {
                  setDeleteModalOpen(false);
                  setSelectedProduct(null);
                }}
              >
                Cancel
              </AlertDialogCancel>
              <AlertDialogAction
                onClick={handleDelete}
                disabled={isDeleting}
                className="bg-red-600 hover:bg-red-700"
              >
                {isDeleting ? 'Deleting...' : 'Delete'}
              </AlertDialogAction>
            </AlertDialogFooter>
          </AlertDialogContent>
        </AlertDialog>

        {/* Bulk Delete Modal */}
        <AlertDialog open={bulkDeleteModalOpen} onOpenChange={setBulkDeleteModalOpen}>
          <AlertDialogContent>
            <AlertDialogHeader>
              <AlertDialogTitle>Delete Multiple Products?</AlertDialogTitle>
              <AlertDialogDescription>
                This will permanently delete <strong>{selectedRows.length}</strong> products. This action cannot be undone.
              </AlertDialogDescription>
            </AlertDialogHeader>
            <AlertDialogFooter>
              <AlertDialogCancel
                onClick={() => {
                  setBulkDeleteModalOpen(false);
                }}
              >
                Cancel
              </AlertDialogCancel>
              <AlertDialogAction
                onClick={handleBulkDelete}
                disabled={isBulkDeleting}
                className="bg-red-600 hover:bg-red-700"
              >
                {isBulkDeleting ? 'Deleting...' : 'Delete All'}
              </AlertDialogAction>
            </AlertDialogFooter>
          </AlertDialogContent>
        </AlertDialog>
      </div>
    </main>
  );
}
