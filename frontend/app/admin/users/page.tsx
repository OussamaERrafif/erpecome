'use client';

import { useState } from 'react';
import { Plus, Download } from 'lucide-react';
import { DataTable } from '@/components/admin/data-table';
import { BulkActions } from '@/components/admin/bulk-actions';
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
import { getMockUsers } from '@/lib/mock-data';

export default function UsersPage() {
  const [searchTerm, setSearchTerm] = useState('');
  const [roleFilter, setRoleFilter] = useState<string>('all');
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [selectedRows, setSelectedRows] = useState<Set<string>>(new Set());
  const users = getMockUsers();

  const filteredUsers = users.filter((user) => {
    const matchesSearch =
      user.email.toLowerCase().includes(searchTerm.toLowerCase()) ||
      user.first_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      user.last_name.toLowerCase().includes(searchTerm.toLowerCase());

    const matchesRole =
      roleFilter === 'all' || user.roles.some((r) => r.name === roleFilter);
    const matchesStatus =
      statusFilter === 'all' || user.status === statusFilter;

    return matchesSearch && matchesRole && matchesStatus;
  });

  const columns = [
    {
      key: 'email',
      label: 'Email',
      sortable: true,
      render: (value: string, row: any) => (
        <div>
          <p className="font-medium text-slate-900">{row.email}</p>
          <p className="text-sm text-slate-500">
            {row.first_name} {row.last_name}
          </p>
        </div>
      ),
    },
    {
      key: 'roles',
      label: 'Role',
      sortable: true,
      render: (value: any[]) => (
        <span className="px-2 py-1 bg-slate-100 text-slate-700 text-sm rounded">
          {value[0]?.display_name || 'User'}
        </span>
      ),
    },
    {
      key: 'status',
      label: 'Status',
      sortable: true,
      render: (value: string) => (
        <span
          className={`px-2 py-1 rounded text-sm font-medium ${
            value === 'active'
              ? 'bg-green-100 text-green-700'
              : value === 'inactive'
                ? 'bg-gray-100 text-gray-700'
                : 'bg-red-100 text-red-700'
          }`}
        >
          {value.charAt(0).toUpperCase() + value.slice(1)}
        </span>
      ),
    },
    {
      key: 'last_login_at',
      label: 'Last Login',
      sortable: true,
      render: (value: string) => new Date(value).toLocaleDateString(),
    },
    {
      key: 'created_at',
      label: 'Created',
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
            <h1 className="text-3xl font-bold text-slate-900">Users</h1>
            <p className="text-slate-600 mt-1">Manage your users and permissions</p>
          </div>
          <div className="flex gap-3">
            <Button variant="outline" className="gap-2">
              <Download size={18} />
              Export
            </Button>
            <Button className="gap-2 bg-slate-900 hover:bg-slate-800">
              <Plus size={18} />
              Add User
            </Button>
          </div>
        </div>

        {/* Bulk Actions */}
        <BulkActions
          selectedCount={selectedRows.size}
          onExport={() => console.log('Export')}
          onDelete={() => setSelectedRows(new Set())}
        />

        {/* Filters */}
        <Card className="p-4 mb-6">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <Input
              placeholder="Search users..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="border-slate-200"
            />
            <Select value={roleFilter} onValueChange={setRoleFilter}>
              <SelectTrigger className="border-slate-200">
                <SelectValue placeholder="Filter by role" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Roles</SelectItem>
                <SelectItem value="superadmin">Super Admin</SelectItem>
                <SelectItem value="admin">Admin</SelectItem>
                <SelectItem value="user">User</SelectItem>
              </SelectContent>
            </Select>
            <Select value={statusFilter} onValueChange={setStatusFilter}>
              <SelectTrigger className="border-slate-200">
                <SelectValue placeholder="Filter by status" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Status</SelectItem>
                <SelectItem value="active">Active</SelectItem>
                <SelectItem value="inactive">Inactive</SelectItem>
                <SelectItem value="suspended">Suspended</SelectItem>
              </SelectContent>
            </Select>
            <Button
              variant="outline"
              onClick={() => {
                setSearchTerm('');
                setRoleFilter('all');
                setStatusFilter('all');
              }}
            >
              Reset Filters
            </Button>
          </div>
        </Card>

        {/* Data Table */}
        <DataTable
          columns={columns}
          data={filteredUsers}
          actions={[
            { label: 'View Details', action: (row) => console.log(row) },
            { label: 'Edit', action: (row) => console.log(row) },
            { label: 'Suspend', action: (row) => console.log(row) },
            { label: 'Delete', action: (row) => console.log(row) },
          ]}
          selectedRows={selectedRows}
          setSelectedRows={setSelectedRows}
        />
      </div>
    </main>
  );
}
