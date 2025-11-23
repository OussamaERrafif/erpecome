// Mock data for the admin panel
import { faker } from '@faker-js/faker';

export interface MockUser {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  roles: Array<{ name: string; display_name: string }>;
  status: 'active' | 'inactive' | 'suspended';
  last_login_at: string;
  created_at: string;
  avatar_url?: string;
}

export interface MockOrder {
  id: string;
  user_id: string;
  order_number: string;
  total_amount: number;
  status: 'pending' | 'processing' | 'shipped' | 'delivered' | 'cancelled';
  created_at: string;
  items_count: number;
}

export interface MockProduct {
  id: string;
  name: string;
  sku: string;
  price: number;
  stock: number;
  status: 'active' | 'inactive' | 'discontinued';
  category: string;
  created_at: string;
}

export interface DashboardMetrics {
  total_revenue: number;
  revenue_change_percentage: number;
  total_orders: number;
  orders_change_percentage: number;
  active_users: number;
  users_change_percentage: number;
  conversion_rate: number;
  conversion_change_percentage: number;
}

export interface Alert {
  id: string;
  type: 'critical' | 'warning' | 'info';
  title: string;
  description: string;
  timestamp: string;
  read: boolean;
}

// Generate mock users
export const generateMockUsers = (count: number = 50): MockUser[] => {
  return Array.from({ length: count }, (_, i) => ({
    id: `usr_${i + 1}`,
    email: faker.internet.email(),
    first_name: faker.person.firstName(),
    last_name: faker.person.lastName(),
    roles:
      i === 0
        ? [{ name: 'superadmin', display_name: 'Super Admin' }]
        : i < 5
          ? [{ name: 'admin', display_name: 'Admin' }]
          : [{ name: 'user', display_name: 'User' }],
    status: faker.helpers.arrayElement(['active', 'inactive', 'suspended']),
    last_login_at: faker.date.recent().toISOString(),
    created_at: faker.date.past().toISOString(),
    avatar_url: faker.image.avatar(),
  }));
};

// Generate mock orders
export const generateMockOrders = (count: number = 100): MockOrder[] => {
  return Array.from({ length: count }, (_, i) => ({
    id: `ord_${i + 1}`,
    user_id: `usr_${Math.floor(Math.random() * 50) + 1}`,
    order_number: `#${String(100000 + i).slice(-6)}`,
    total_amount: Math.floor(Math.random() * 5000) + 50,
    status: faker.helpers.arrayElement([
      'pending',
      'processing',
      'shipped',
      'delivered',
      'cancelled',
    ]),
    created_at: faker.date.recent({ days: 90 }).toISOString(),
    items_count: Math.floor(Math.random() * 10) + 1,
  }));
};

// Generate mock products
export const generateMockProducts = (count: number = 100): MockProduct[] => {
  const categories = ['Electronics', 'Clothing', 'Home', 'Sports', 'Books'];
  return Array.from({ length: count }, (_, i) => ({
    id: `prod_${i + 1}`,
    name: faker.commerce.productName(),
    sku: `SKU-${String(10000 + i).slice(-5)}`,
    price: Math.floor(Math.random() * 10000) + 10,
    stock: Math.floor(Math.random() * 1000),
    status: faker.helpers.arrayElement(['active', 'inactive', 'discontinued']),
    category: faker.helpers.arrayElement(categories),
    created_at: faker.date.past().toISOString(),
  }));
};

// Generate dashboard metrics
export const generateDashboardMetrics = (): DashboardMetrics => ({
  total_revenue: 125430.5,
  revenue_change_percentage: 12.5,
  total_orders: 1247,
  orders_change_percentage: 8.2,
  active_users: 892,
  users_change_percentage: 5.1,
  conversion_rate: 3.24,
  conversion_change_percentage: 2.3,
});

// Generate alerts
export const generateAlerts = (): Alert[] => [
  {
    id: 'alert_1',
    type: 'critical',
    title: 'Security Alert',
    description: 'Unusual login activity detected from 192.168.1.1',
    timestamp: new Date(Date.now() - 1000 * 60 * 5).toISOString(),
    read: false,
  },
  {
    id: 'alert_2',
    type: 'warning',
    title: 'Low Stock',
    description: 'Product "Premium Headphones" stock below 10 units',
    timestamp: new Date(Date.now() - 1000 * 60 * 30).toISOString(),
    read: false,
  },
  {
    id: 'alert_3',
    type: 'warning',
    title: 'Payment Failed',
    description: 'Order #100234 payment failed - requires manual review',
    timestamp: new Date(Date.now() - 1000 * 60 * 45).toISOString(),
    read: true,
  },
  {
    id: 'alert_4',
    type: 'info',
    title: 'System Update',
    description: 'Scheduled maintenance window tonight at 2 AM UTC',
    timestamp: new Date(Date.now() - 1000 * 60 * 120).toISOString(),
    read: true,
  },
];

// Cache the generated data
let cachedUsers: MockUser[] | null = null;
let cachedOrders: MockOrder[] | null = null;
let cachedProducts: MockProduct[] | null = null;

export const getMockUsers = (): MockUser[] => {
  if (!cachedUsers) {
    cachedUsers = generateMockUsers(50);
  }
  return cachedUsers;
};

export const getMockOrders = (): MockOrder[] => {
  if (!cachedOrders) {
    cachedOrders = generateMockOrders(100);
  }
  return cachedOrders;
};

export const getMockProducts = (): MockProduct[] => {
  if (!cachedProducts) {
    cachedProducts = generateMockProducts(100);
  }
  return cachedProducts;
};

// Revenue chart data
export const getRevenueChartData = () => [
  { month: 'Jan', revenue: 4000, orders: 240 },
  { month: 'Feb', revenue: 3000, orders: 221 },
  { month: 'Mar', revenue: 2000, orders: 229 },
  { month: 'Apr', revenue: 2780, orders: 200 },
  { month: 'May', revenue: 1890, orders: 229 },
  { month: 'Jun', revenue: 2390, orders: 200 },
  { month: 'Jul', revenue: 3490, orders: 210 },
];

// User activity heatmap data
export const getUserActivityData = () => ({
  Monday: 1200,
  Tuesday: 1400,
  Wednesday: 1100,
  Thursday: 1600,
  Friday: 1900,
  Saturday: 1300,
  Sunday: 900,
});
