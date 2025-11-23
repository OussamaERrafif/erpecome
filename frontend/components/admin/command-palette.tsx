'use client';

import { useEffect, useState } from 'react';
import { Search, X } from 'lucide-react';
import { useRouter } from 'next/navigation';

interface CommandItem {
  id: string;
  label: string;
  description: string;
  action: string;
}

const commands: CommandItem[] = [
  { id: '1', label: 'Dashboard', description: 'Go to dashboard', action: '/admin/dashboard' },
  { id: '2', label: 'Users', description: 'Manage users', action: '/admin/users' },
  { id: '3', label: 'Orders', description: 'View orders', action: '/admin/orders' },
  { id: '4', label: 'Products', description: 'Manage products', action: '/admin/products' },
  { id: '5', label: 'Analytics', description: 'View analytics', action: '/admin/analytics' },
  { id: '6', label: 'Settings', description: 'Admin settings', action: '/admin/settings' },
];

export function CommandPalette() {
  const [open, setOpen] = useState(false);
  const [search, setSearch] = useState('');
  const [selectedIndex, setSelectedIndex] = useState(0);
  const router = useRouter();

  const filtered = commands.filter(
    (cmd) =>
      cmd.label.toLowerCase().includes(search.toLowerCase()) ||
      cmd.description.toLowerCase().includes(search.toLowerCase())
  );

  useEffect(() => {
    const down = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault();
        setOpen((open) => !open);
      }
    };

    document.addEventListener('keydown', down);
    return () => document.removeEventListener('keydown', down);
  }, []);

  const handleSelect = (action: string) => {
    router.push(action);
    setOpen(false);
    setSearch('');
  };

  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 bg-black/50 flex items-start justify-center pt-32">
      <div className="w-full max-w-lg rounded-lg bg-white shadow-lg">
        <div className="flex items-center border-b border-slate-200 px-4 py-3">
          <Search size={18} className="text-slate-400" />
          <input
            autoFocus
            placeholder="Type a command..."
            value={search}
            onChange={(e) => {
              setSearch(e.target.value);
              setSelectedIndex(0);
            }}
            className="ml-2 flex-1 outline-none bg-transparent"
          />
          <button onClick={() => setOpen(false)}>
            <X size={18} className="text-slate-400" />
          </button>
        </div>
        <div className="max-h-96 overflow-y-auto">
          {filtered.length === 0 ? (
            <div className="px-4 py-8 text-center text-slate-600">
              No commands found
            </div>
          ) : (
            filtered.map((cmd, idx) => (
              <div
                key={cmd.id}
                className={`cursor-pointer px-4 py-3 ${
                  idx === selectedIndex ? 'bg-slate-100' : ''
                } hover:bg-slate-50`}
                onClick={() => handleSelect(cmd.action)}
              >
                <p className="font-medium text-slate-900">{cmd.label}</p>
                <p className="text-sm text-slate-600">{cmd.description}</p>
              </div>
            ))
          )}
        </div>
        <div className="border-t border-slate-200 bg-slate-50 px-4 py-2 text-xs text-slate-500">
          Press ESC to close
        </div>
      </div>
    </div>
  );
}
