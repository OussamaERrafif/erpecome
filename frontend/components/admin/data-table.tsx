'use client';

import { useState } from 'react';
import { ChevronUp, ChevronDown, ChevronsUpDown, MoreHorizontal } from 'lucide-react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Checkbox } from '@/components/ui/checkbox';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';

interface Column {
  key: string;
  label: string;
  sortable?: boolean;
  render?: (value: any, row: any) => React.ReactNode;
}

interface Action {
  label: string;
  action: (row: any) => void;
  icon?: any;
  variant?: 'default' | 'destructive';
}

interface DataTableProps {
  columns: Column[];
  data: any[];
  onRowClick?: (row: any) => void;
  actions?: Action[];
  onSelectionChange?: (rows: any[]) => void;
}

export function DataTable({
  columns,
  data,
  onRowClick,
  actions,
  onSelectionChange,
}: DataTableProps) {
  const [sortKey, setSortKey] = useState<string | null>(null);
  const [sortDir, setSortDir] = useState<'asc' | 'desc'>('asc');
  const [selectedRows, setSelectedRows] = useState<Set<string>>(new Set());

  const handleSort = (key: string) => {
    if (sortKey === key) {
      setSortDir(sortDir === 'asc' ? 'desc' : 'asc');
    } else {
      setSortKey(key);
      setSortDir('asc');
    }
  };

  const toggleRow = (id: string) => {
    const newSelected = new Set(selectedRows);
    if (newSelected.has(id)) {
      newSelected.delete(id);
    } else {
      newSelected.add(id);
    }
    setSelectedRows(newSelected);
    
    // Notify parent of selection change
    if (onSelectionChange) {
      const selectedData = data.filter((row) => newSelected.has(row.id));
      onSelectionChange(selectedData);
    }
  };

  const toggleAll = () => {
    let newSelected: Set<string>;
    if (selectedRows.size === data.length) {
      newSelected = new Set();
    } else {
      newSelected = new Set(data.map((row) => row.id));
    }
    setSelectedRows(newSelected);
    
    // Notify parent of selection change
    if (onSelectionChange) {
      const selectedData = data.filter((row) => newSelected.has(row.id));
      onSelectionChange(selectedData);
    }
  };

  return (
    <Card>
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr className="border-b border-slate-200 bg-slate-50">
              <th className="px-6 py-3 text-left">
                <Checkbox
                  checked={
                    selectedRows.size > 0 && selectedRows.size === data.length
                  }
                  onCheckedChange={() => toggleAll()}
                />
              </th>
              {columns.map((col) => (
                <th
                  key={col.key}
                  className="px-6 py-3 text-left text-sm font-semibold text-slate-600 cursor-pointer"
                  onClick={() => col.sortable && handleSort(col.key)}
                >
                  <div className="flex items-center gap-2">
                    {col.label}
                    {col.sortable &&
                      (sortKey === col.key ? (
                        sortDir === 'asc' ? (
                          <ChevronUp size={16} />
                        ) : (
                          <ChevronDown size={16} />
                        )
                      ) : (
                        <ChevronsUpDown size={16} className="opacity-40" />
                      ))}
                  </div>
                </th>
              ))}
              {actions && <th className="px-6 py-3 text-left">Actions</th>}
            </tr>
          </thead>
          <tbody>
            {data.map((row) => (
              <tr
                key={row.id}
                className="border-b border-slate-100 hover:bg-slate-50 cursor-pointer"
              >
                <td className="px-6 py-3">
                  <Checkbox
                    checked={selectedRows.has(row.id)}
                    onCheckedChange={() => toggleRow(row.id)}
                  />
                </td>
                {columns.map((col) => (
                  <td
                    key={col.key}
                    className="px-6 py-3 text-sm text-slate-900"
                    onClick={() => onRowClick?.(row)}
                  >
                    {col.render
                      ? col.render(row[col.key], row)
                      : row[col.key]}
                  </td>
                ))}
                {actions && (
                  <td className="px-6 py-3">
                    <DropdownMenu>
                      <DropdownMenuTrigger asChild>
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={(e) => e.stopPropagation()}
                        >
                          <MoreHorizontal size={16} />
                        </Button>
                      </DropdownMenuTrigger>
                      <DropdownMenuContent align="end">
                        {actions.map((action) => {
                          const Icon = action.icon;
                          return (
                            <DropdownMenuItem
                              key={action.label}
                              onClick={() => action.action(row)}
                              className={
                                action.variant === 'destructive'
                                  ? 'text-red-600 focus:text-red-600'
                                  : ''
                              }
                            >
                              {Icon && <Icon size={16} className="mr-2" />}
                              {action.label}
                            </DropdownMenuItem>
                          );
                        })}
                      </DropdownMenuContent>
                    </DropdownMenu>
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Card>
  );
}
