'use client';

import { Plus, X } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Input } from '@/components/ui/input';

interface FilterRule {
  id: string;
  field: string;
  operator: string;
  value: string;
}

interface FilterBuilderProps {
  filters: FilterRule[];
  onAddFilter: () => void;
  onRemoveFilter: (id: string) => void;
  onUpdateFilter: (id: string, updates: Partial<FilterRule>) => void;
  fields: string[];
}

export function FilterBuilder({
  filters,
  onAddFilter,
  onRemoveFilter,
  onUpdateFilter,
  fields,
}: FilterBuilderProps) {
  return (
    <Card className="p-4">
      <div className="space-y-3">
        {filters.map((filter) => (
          <div key={filter.id} className="flex items-center gap-2">
            <Select
              value={filter.field}
              onValueChange={(value) => onUpdateFilter(filter.id, { field: value })}
            >
              <SelectTrigger className="w-40 border-slate-200">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {fields.map((field) => (
                  <SelectItem key={field} value={field}>
                    {field}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>

            <Select
              value={filter.operator}
              onValueChange={(value) => onUpdateFilter(filter.id, { operator: value })}
            >
              <SelectTrigger className="w-32 border-slate-200">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="equals">Equals</SelectItem>
                <SelectItem value="contains">Contains</SelectItem>
                <SelectItem value="gt">Greater than</SelectItem>
                <SelectItem value="lt">Less than</SelectItem>
              </SelectContent>
            </Select>

            <Input
              value={filter.value}
              onChange={(e) => onUpdateFilter(filter.id, { value: e.target.value })}
              placeholder="Value"
              className="flex-1 border-slate-200"
            />

            <Button
              variant="ghost"
              size="icon"
              onClick={() => onRemoveFilter(filter.id)}
            >
              <X size={18} />
            </Button>
          </div>
        ))}
      </div>

      <Button
        variant="outline"
        size="sm"
        className="mt-3 w-full"
        onClick={onAddFilter}
      >
        <Plus size={16} className="mr-2" />
        Add Filter
      </Button>
    </Card>
  );
}
