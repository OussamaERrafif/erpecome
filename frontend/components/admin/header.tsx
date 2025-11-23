'use client';

import { Bell, Search } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { UserNav } from '@/components/user-nav';

export function AdminHeader() {
  return (
    <header className="fixed top-0 right-0 left-64 bg-background border-b border-border h-16 flex items-center justify-between px-6 z-40">
      <div className="flex-1 flex items-center gap-2 max-w-md">
        <Search size={18} className="text-muted-foreground" />
        <Input
          type="text"
          placeholder="Search users, orders, products..."
          className="bg-transparent border-0 outline-none flex-1 py-2 text-sm"
        />
      </div>

      {/* Right actions */}
      <div className="flex items-center gap-2">
        <Button variant="ghost" size="icon" className="relative">
          <Bell size={20} />
          <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full"></span>
        </Button>

        <UserNav />
      </div>
    </header>
  );
}
