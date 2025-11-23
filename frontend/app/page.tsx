'use client';

import Link from 'next/link';
import { ArrowRight } from 'lucide-react';
import { Button } from '@/components/ui/button';

export default function Home() {
  return (
    <main className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100">
      <div className="max-w-4xl mx-auto px-6 py-20">
        <div className="text-center">
          <h1 className="text-4xl md:text-5xl font-bold text-slate-900 mb-4">
            Enhanced Super Admin Panel
          </h1>
          <p className="text-xl text-slate-600 mb-8 max-w-2xl mx-auto">
            A comprehensive admin dashboard with user management, real-time analytics, order tracking, and advanced data management capabilities.
          </p>
          <Link href="/admin/dashboard">
            <Button className="gap-2 bg-slate-900 hover:bg-slate-800 text-white px-6 py-3 text-lg">
              Enter Admin Panel
              <ArrowRight size={20} />
            </Button>
          </Link>
        </div>

        {/* Features Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-16">
          {[
            {
              title: 'Dashboard',
              description: 'Real-time metrics, revenue charts, and quick actions',
              href: '/admin/dashboard',
            },
            {
              title: 'User Management',
              description: 'Advanced user management with role-based access',
              href: '/admin/users',
            },
            {
              title: 'Orders',
              description: 'Track and manage all customer orders',
              href: '/admin/orders',
            },
            {
              title: 'Products',
              description: 'Manage inventory and product catalog',
              href: '/admin/products',
            },
            {
              title: 'Analytics',
              description: 'Deep insights into your business metrics',
              href: '/admin/analytics',
            },
            {
              title: 'Settings',
              description: 'Configure preferences and security options',
              href: '/admin/settings',
            },
          ].map((feature) => (
            <Link key={feature.href} href={feature.href}>
              <div className="bg-white p-6 rounded-lg border border-slate-200 hover:border-slate-300 hover:shadow-lg transition-all cursor-pointer">
                <h3 className="text-lg font-semibold text-slate-900 mb-2">
                  {feature.title}
                </h3>
                <p className="text-slate-600">{feature.description}</p>
              </div>
            </Link>
          ))}
        </div>
      </div>
    </main>
  );
}
