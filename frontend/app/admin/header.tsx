'use client';

import { Bell, User, Search } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { CommandPalette } from '@/components/admin/command-palette';

export function AdminHeader() {
  return (
    <>
      <CommandPalette />
      <header className="fixed top-0 right-0 left-64 bg-white border-b border-slate-200 h-16 flex items-center justify-between px-6 z-40">
        {/* Search */}
        <div className="flex-1 flex items-center gap-2 bg-slate-50 rounded-lg px-3 max-w-md cursor-pointer hover:bg-slate-100 transition-colors" onClick={() => document.dispatchEvent(new KeyboardEvent('keydown', { key: 'k', ctrlKey: true }))}>
          <Search size={18} className="text-slate-400" />
          <input
            type="text"
            placeholder="Search... (Ctrl+K)"
            className="bg-transparent outline-none flex-1 py-2 text-sm"
            disabled
          />
        </div>

        {/* Right actions */}
        <div className="flex items-center gap-4">
          <Button variant="ghost" size="icon" className="relative">
            <Bell size={20} />
            <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full"></span>
          </Button>
          <Button variant="ghost" size="icon">
            <User size={20} />
          </Button>
        </div>
      </header>
    </>
  );
}
