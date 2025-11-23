'use client';

import { BarChart3, DollarSign, ShoppingCart, Users } from 'lucide-react';
import { MetricCard } from '@/components/admin/metric-card';
import { AlertItem } from '@/components/admin/alert-item';
import { ChartCard } from '@/components/admin/chart-card';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import {
  useReadOrdersApiV1OrdersGetQuery,
  useReadUsersApiV1UsersGetQuery,
  useReadProductsApiV1ProductsGetQuery,
  useHealthCheckApiV1HealthGetQuery,
} from '@/lib/store/services/generatedApi';
import { Skeleton } from '@/components/ui/skeleton';

export default function DashboardPage() {
  // API hooks
  const { data: orders, isLoading: ordersLoading } = useReadOrdersApiV1OrdersGetQuery({ limit: 100 });
  const { data: users, isLoading: usersLoading } = useReadUsersApiV1UsersGetQuery({ limit: 100 });
  const { data: products, isLoading: productsLoading } = useReadProductsApiV1ProductsGetQuery({ limit: 100 });
  const { data: health, isLoading: healthLoading } = useHealthCheckApiV1HealthGetQuery();

  // Fallback to mock if API fails (optional)
  // const metrics = generateDashboardMetrics();
  // const alerts = generateAlerts();
  // const chartData = getRevenueChartData();

  // Example metrics from API
  const totalRevenue = orders?.reduce((sum: number, o: any) => sum + (Number(o.total_amount) || 0), 0) || 0;
  const totalOrders = orders?.length || 0;
  const activeUsers = users?.length || 0;
  const conversionRate = totalOrders && users ? ((totalOrders / users.length) * 100).toFixed(2) : '0.00';

  // Example: show loading skeletons if any are loading
  const loading = ordersLoading || usersLoading || productsLoading || healthLoading;

  return (
    <main className="ml-64 pt-20 px-6 pb-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-slate-900">Dashboard</h1>
          <p className="text-slate-600 mt-1">Welcome back! Here's your performance overview.</p>
        </div>

        {/* Metrics Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          {loading ? (
            Array.from({ length: 4 }).map((_, i) => (
              <Skeleton key={i} className="h-32 w-full rounded-xl" />
            ))
          ) : (
            <>
              <MetricCard
                title="Total Revenue"
                value={`$${totalRevenue.toLocaleString()}`}
                change={0} // You can calculate change % if you have previous data
                icon={<DollarSign size={24} />}
              />
              <MetricCard
                title="Total Orders"
                value={totalOrders}
                change={0}
                icon={<ShoppingCart size={24} />}
              />
              <MetricCard
                title="Active Users"
                value={activeUsers}
                change={0}
                icon={<Users size={24} />}
              />
              <MetricCard
                title="Conversion Rate"
                value={`${conversionRate}%`}
                change={0}
                icon={<BarChart3 size={24} />}
              />
            </>
          )}
        </div>

        {/* Charts Section */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
          <div className="lg:col-span-2">
            {/* You can replace ChartCard with a real chart using orders/products data */}
            <ChartCard title="Revenue Overview" data={[]} height={350} />
          </div>

          {/* Quick Actions */}
          <Card>
            <CardHeader>
              <CardTitle>Quick Actions</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <Button className="w-full justify-start bg-slate-100 text-slate-900 hover:bg-slate-200">
                Create New User
              </Button>
              <Button className="w-full justify-start bg-slate-100 text-slate-900 hover:bg-slate-200">
                View Reports
              </Button>
              <Button className="w-full justify-start bg-slate-100 text-slate-900 hover:bg-slate-200">
                Manage Products
              </Button>
              <Button className="w-full justify-start bg-slate-100 text-slate-900 hover:bg-slate-200">
                Settings
              </Button>
            </CardContent>
          </Card>
        </div>

        {/* Alerts Section */}
        <div>
          <h2 className="text-xl font-bold text-slate-900 mb-4">Recent Alerts</h2>
          <div className="space-y-3">
            {/* Example: show API health as an alert */}
            {health && (
              <AlertItem
                key="api-health"
                type={health.status === 'healthy' ? 'info' : 'critical'}
                title="API Health"
                description={`API is ${health.status}`}
                timestamp={new Date().toISOString()}
              />
            )}
            {/* You can map more alerts from API or fallback to mock-data */}
          </div>
        </div>
      </div>
    </main>
  );
}
