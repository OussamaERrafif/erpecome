'use client';

import { BarChart3, TrendingUp } from 'lucide-react';
import { ChartCard } from '@/components/admin/chart-card';
import { Card } from '@/components/ui/card';
import {
  useReadOrdersApiV1OrdersGetQuery,
  useReadUsersApiV1UsersGetQuery,
  useReadProductsApiV1ProductsGetQuery,
} from '@/lib/store/services/generatedApi';
import { Skeleton } from '@/components/ui/skeleton';

export default function AnalyticsPage() {
  // API hooks
  const { data: orders, isLoading: ordersLoading } = useReadOrdersApiV1OrdersGetQuery({ limit: 100 });
  const { data: users, isLoading: usersLoading } = useReadUsersApiV1UsersGetQuery({ limit: 100 });
  const { data: products, isLoading: productsLoading } = useReadProductsApiV1ProductsGetQuery({ limit: 100 });

  // Example: Calculate metrics from API
  const avgOrderValue = orders && orders.length > 0
    ? (orders.reduce((sum: number, o: any) => sum + (Number(o.total_amount) || 0), 0) / orders.length).toFixed(2)
    : '0.00';
  const customerRetention = users && users.length > 0 ? '87.3' : '0.0'; // Placeholder, needs real logic
  const avgSessionDuration = '4m 32s'; // Placeholder, needs real logic

  const loading = ordersLoading || usersLoading || productsLoading;

  // Chart data (replace with real API data if available)
  // const revenueData = getRevenueChartData();
  // const activityData = getUserActivityData();

  return (
    <main className="ml-64 pt-20 px-6 pb-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-slate-900">Analytics</h1>
          <p className="text-slate-600 mt-1">Track your business performance and metrics</p>
        </div>

        {/* Charts Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          {/* You can replace ChartCard with a real chart using orders/products data */}
          <ChartCard title="Revenue Trends" data={[]} height={350} />

          <Card className="p-6">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-lg font-semibold text-slate-900">User Activity</h3>
              <BarChart3 size={18} className="text-slate-400" />
            </div>
            {/* You can replace this with a real chart using users/orders data */}
            <Skeleton className="h-[350px] w-full rounded-xl" />
          </Card>
        </div>

        {/* Key Metrics */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {loading ? (
            Array.from({ length: 3 }).map((_, i) => (
              <Skeleton key={i} className="h-32 w-full rounded-xl" />
            ))
          ) : (
            <>
              <Card className="p-6">
                <div className="flex items-start justify-between">
                  <div>
                    <p className="text-sm font-medium text-slate-600">Avg Order Value</p>
                    <p className="text-2xl font-bold text-slate-900 mt-2">${avgOrderValue}</p>
                  </div>
                  <TrendingUp size={24} className="text-green-600" />
                </div>
              </Card>

              <Card className="p-6">
                <div className="flex items-start justify-between">
                  <div>
                    <p className="text-sm font-medium text-slate-600">Customer Retention</p>
                    <p className="text-2xl font-bold text-slate-900 mt-2">{customerRetention}%</p>
                  </div>
                  <TrendingUp size={24} className="text-green-600" />
                </div>
              </Card>

              <Card className="p-6">
                <div className="flex items-start justify-between">
                  <div>
                    <p className="text-sm font-medium text-slate-600">Avg Session Duration</p>
                    <p className="text-2xl font-bold text-slate-900 mt-2">{avgSessionDuration}</p>
                  </div>
                  <TrendingUp size={24} className="text-green-600" />
                </div>
              </Card>
            </>
          )}
        </div>
      </div>
    </main>
  );
}
