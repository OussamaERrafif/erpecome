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
  useReadOrdersApiV1OrdersGetQuery,
  useCreateOrderApiV1OrdersPostMutation,
  useUpdateOrderApiV1OrdersOrderIdPutMutation,
  useDeleteOrderApiV1OrdersOrderIdDeleteMutation,
  useBulkCreateOrdersApiV1OrdersBulkPostMutation,
  useBulkUpdateOrdersApiV1OrdersBulkPutMutation,
  useBulkDeleteOrdersApiV1OrdersBulkDeleteMutation,
} from '@/lib/store/services/generatedApi';
import { Skeleton } from '@/components/ui/skeleton';

export default function OrdersPage() {
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [selectedRows, setSelectedRows] = useState<any[]>([]);
  
  // Modal states
  const [createModalOpen, setCreateModalOpen] = useState(false);
  const [updateModalOpen, setUpdateModalOpen] = useState(false);
  const [deleteModalOpen, setDeleteModalOpen] = useState(false);
  const [bulkDeleteModalOpen, setBulkDeleteModalOpen] = useState(false);
  const [selectedOrder, setSelectedOrder] = useState<any>(null);

  // Form states
  const [formData, setFormData] = useState({
    user_id: '',
    total_amount: '',
    status: 'pending',
    shipping_address_id: '',
    billing_address_id: '',
    notes: '',
  });

  const { toast } = useToast();
  const { data: orders, isLoading } = useReadOrdersApiV1OrdersGetQuery({ limit: 100 });
  
  // Mutations
  const [createOrder, { isLoading: isCreating }] = useCreateOrderApiV1OrdersPostMutation();
  const [updateOrder, { isLoading: isUpdating }] = useUpdateOrderApiV1OrdersOrderIdPutMutation();
  const [deleteOrder, { isLoading: isDeleting }] = useDeleteOrderApiV1OrdersOrderIdDeleteMutation();
  const [bulkCreateOrders] = useBulkCreateOrdersApiV1OrdersBulkPostMutation();
  const [bulkUpdateOrders] = useBulkUpdateOrdersApiV1OrdersBulkPutMutation();
  const [bulkDeleteOrders, { isLoading: isBulkDeleting }] = useBulkDeleteOrdersApiV1OrdersBulkDeleteMutation();

  // Handlers
  const handleCreate = async () => {
    try {
      await createOrder({
        orderCreate: {
          user_id: formData.user_id,
          total_amount: parseFloat(formData.total_amount),
          status: formData.status as any,
          shipping_address_id: formData.shipping_address_id || undefined,
          billing_address_id: formData.billing_address_id || undefined,
          notes: formData.notes || undefined,
        },
      }).unwrap();
      
      toast({
        title: 'Success',
        description: 'Order created successfully',
      });
      setCreateModalOpen(false);
      resetForm();
    } catch (error: any) {
      toast({
        title: 'Error',
        description: error?.data?.detail || 'Failed to create order',
        variant: 'destructive',
      });
    }
  };

  const handleUpdate = async () => {
    if (!selectedOrder) return;
    
    try {
      await updateOrder({
        orderId: selectedOrder.id,
        orderUpdate: {
          status: formData.status as any,
          notes: formData.notes || undefined,
        },
      }).unwrap();
      
      toast({
        title: 'Success',
        description: 'Order updated successfully',
      });
      setUpdateModalOpen(false);
      setSelectedOrder(null);
      resetForm();
    } catch (error: any) {
      toast({
        title: 'Error',
        description: error?.data?.detail || 'Failed to update order',
        variant: 'destructive',
      });
    }
  };

  const handleDelete = async () => {
    if (!selectedOrder) return;
    
    try {
      await deleteOrder({ orderId: selectedOrder.id }).unwrap();
      
      toast({
        title: 'Success',
        description: 'Order deleted successfully',
      });
      setDeleteModalOpen(false);
      setSelectedOrder(null);
    } catch (error: any) {
      toast({
        title: 'Error',
        description: error?.data?.detail || 'Failed to delete order',
        variant: 'destructive',
      });
    }
  };

  const handleBulkDelete = async () => {
    if (selectedRows.length === 0) return;
    
    try {
      const ids = selectedRows.map(row => row.id);
      await bulkDeleteOrders({ ids }).unwrap();
      
      toast({
        title: 'Success',
        description: `${selectedRows.length} orders deleted successfully`,
      });
      setBulkDeleteModalOpen(false);
      setSelectedRows([]);
    } catch (error: any) {
      toast({
        title: 'Error',
        description: error?.data?.detail || 'Failed to delete orders',
        variant: 'destructive',
      });
    }
  };

  const resetForm = () => {
    setFormData({
      user_id: '',
      total_amount: '',
      status: 'pending',
      shipping_address_id: '',
      billing_address_id: '',
      notes: '',
    });
  };

  const openUpdateModal = (order: any) => {
    setSelectedOrder(order);
    setFormData({
      user_id: order.user_id,
      total_amount: order.total_amount.toString(),
      status: order.status,
      shipping_address_id: order.shipping_address_id || '',
      billing_address_id: order.billing_address_id || '',
      notes: order.notes || '',
    });
    setUpdateModalOpen(true);
  };

  const openDeleteModal = (order: any) => {
    setSelectedOrder(order);
    setDeleteModalOpen(true);
  };

  const filteredOrders = (orders || []).filter((order: any) => {
    const matchesSearch =
      order.order_number?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      order.user_id?.toLowerCase().includes(searchTerm.toLowerCase());

    const matchesStatus = statusFilter === 'all' || order.status === statusFilter;

    return matchesSearch && matchesStatus;
  });

  const columns = [
    {
      key: 'order_number',
      label: 'Order Number',
      sortable: true,
    },
    {
      key: 'user_id',
      label: 'Customer ID',
      sortable: true,
    },
    {
      key: 'total_amount',
      label: 'Total Amount',
      sortable: true,
      render: (value: number) => `$${Number(value).toLocaleString()}`,
    },
    {
      key: 'status',
      label: 'Status',
      sortable: true,
      render: (value: string) => (
        <span
          className={`px-2 py-1 rounded text-sm font-medium ${
            value === 'delivered'
              ? 'bg-green-100 text-green-700'
              : value === 'shipped'
                ? 'bg-blue-100 text-blue-700'
                : value === 'pending'
                  ? 'bg-amber-100 text-amber-700'
                  : value === 'cancelled'
                    ? 'bg-red-100 text-red-700'
                    : 'bg-slate-100 text-slate-700'
          }`}
        >
          {value.charAt(0).toUpperCase() + value.slice(1)}
        </span>
      ),
    },
    {
      key: 'items',
      label: 'Items',
      sortable: false,
      render: (items: any[]) => items?.length ?? 0,
    },
    {
      key: 'created_at',
      label: 'Date',
      sortable: true,
      render: (value: string) => new Date(value).toLocaleDateString(),
    },
  ];

  return (
    <main className="ml-64 pt-20 px-6 pb-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold text-slate-900">Orders</h1>
            <p className="text-slate-600 mt-1">View and manage all orders</p>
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
              New Order
            </Button>
          </div>
        </div>

        {/* Filters */}
        <Card className="p-4 mb-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Input
              placeholder="Search orders..."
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
                <SelectItem value="pending">Pending</SelectItem>
                <SelectItem value="processing">Processing</SelectItem>
                <SelectItem value="shipped">Shipped</SelectItem>
                <SelectItem value="delivered">Delivered</SelectItem>
                <SelectItem value="cancelled">Cancelled</SelectItem>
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
            data={filteredOrders}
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

        {/* Create Order Modal */}
        <Dialog open={createModalOpen} onOpenChange={setCreateModalOpen}>
          <DialogContent className="max-w-2xl">
            <DialogHeader>
              <DialogTitle>Create New Order</DialogTitle>
              <DialogDescription>
                Add a new order to the system
              </DialogDescription>
            </DialogHeader>
            <div className="grid gap-4 py-4">
              <div className="grid gap-2">
                <Label htmlFor="user_id">Customer ID *</Label>
                <Input
                  id="user_id"
                  value={formData.user_id}
                  onChange={(e) =>
                    setFormData({ ...formData, user_id: e.target.value })
                  }
                  placeholder="Enter customer ID"
                />
              </div>
              <div className="grid gap-2">
                <Label htmlFor="total_amount">Total Amount *</Label>
                <Input
                  id="total_amount"
                  type="number"
                  step="0.01"
                  value={formData.total_amount}
                  onChange={(e) =>
                    setFormData({ ...formData, total_amount: e.target.value })
                  }
                  placeholder="0.00"
                />
              </div>
              <div className="grid gap-2">
                <Label htmlFor="status">Status</Label>
                <Select
                  value={formData.status}
                  onValueChange={(value) =>
                    setFormData({ ...formData, status: value })
                  }
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="pending">Pending</SelectItem>
                    <SelectItem value="processing">Processing</SelectItem>
                    <SelectItem value="shipped">Shipped</SelectItem>
                    <SelectItem value="delivered">Delivered</SelectItem>
                    <SelectItem value="cancelled">Cancelled</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div className="grid gap-2">
                  <Label htmlFor="shipping_address_id">Shipping Address ID</Label>
                  <Input
                    id="shipping_address_id"
                    value={formData.shipping_address_id}
                    onChange={(e) =>
                      setFormData({
                        ...formData,
                        shipping_address_id: e.target.value,
                      })
                    }
                    placeholder="Optional"
                  />
                </div>
                <div className="grid gap-2">
                  <Label htmlFor="billing_address_id">Billing Address ID</Label>
                  <Input
                    id="billing_address_id"
                    value={formData.billing_address_id}
                    onChange={(e) =>
                      setFormData({
                        ...formData,
                        billing_address_id: e.target.value,
                      })
                    }
                    placeholder="Optional"
                  />
                </div>
              </div>
              <div className="grid gap-2">
                <Label htmlFor="notes">Notes</Label>
                <Textarea
                  id="notes"
                  value={formData.notes}
                  onChange={(e) =>
                    setFormData({ ...formData, notes: e.target.value })
                  }
                  placeholder="Optional notes"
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
                {isCreating ? 'Creating...' : 'Create Order'}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>

        {/* Update Order Modal */}
        <Dialog open={updateModalOpen} onOpenChange={setUpdateModalOpen}>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Update Order</DialogTitle>
              <DialogDescription>
                Update order {selectedOrder?.order_number}
              </DialogDescription>
            </DialogHeader>
            <div className="grid gap-4 py-4">
              <div className="grid gap-2">
                <Label htmlFor="update_status">Status</Label>
                <Select
                  value={formData.status}
                  onValueChange={(value) =>
                    setFormData({ ...formData, status: value })
                  }
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="pending">Pending</SelectItem>
                    <SelectItem value="processing">Processing</SelectItem>
                    <SelectItem value="shipped">Shipped</SelectItem>
                    <SelectItem value="delivered">Delivered</SelectItem>
                    <SelectItem value="cancelled">Cancelled</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div className="grid gap-2">
                <Label htmlFor="update_notes">Notes</Label>
                <Textarea
                  id="update_notes"
                  value={formData.notes}
                  onChange={(e) =>
                    setFormData({ ...formData, notes: e.target.value })
                  }
                  placeholder="Optional notes"
                  rows={3}
                />
              </div>
            </div>
            <DialogFooter>
              <Button
                variant="outline"
                onClick={() => {
                  setUpdateModalOpen(false);
                  setSelectedOrder(null);
                  resetForm();
                }}
              >
                Cancel
              </Button>
              <Button onClick={handleUpdate} disabled={isUpdating}>
                {isUpdating ? 'Updating...' : 'Update Order'}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>

        {/* Delete Order Modal */}
        <AlertDialog open={deleteModalOpen} onOpenChange={setDeleteModalOpen}>
          <AlertDialogContent>
            <AlertDialogHeader>
              <AlertDialogTitle>Are you sure?</AlertDialogTitle>
              <AlertDialogDescription>
                This will permanently delete order{' '}
                <strong>{selectedOrder?.order_number}</strong>. This action
                cannot be undone.
              </AlertDialogDescription>
            </AlertDialogHeader>
            <AlertDialogFooter>
              <AlertDialogCancel
                onClick={() => {
                  setDeleteModalOpen(false);
                  setSelectedOrder(null);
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
        <AlertDialog
          open={bulkDeleteModalOpen}
          onOpenChange={setBulkDeleteModalOpen}
        >
          <AlertDialogContent>
            <AlertDialogHeader>
              <AlertDialogTitle>Delete Multiple Orders?</AlertDialogTitle>
              <AlertDialogDescription>
                This will permanently delete <strong>{selectedRows.length}</strong>{' '}
                orders. This action cannot be undone.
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
