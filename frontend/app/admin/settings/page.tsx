'use client';

import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Switch } from '@/components/ui/switch';

export default function SettingsPage() {
  return (
    <main className="ml-64 pt-20 px-6 pb-6">
      <div className="max-w-2xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-slate-900">Settings</h1>
          <p className="text-slate-600 mt-1">Manage your admin panel preferences</p>
        </div>

        {/* General Settings */}
        <Card className="p-6 mb-6">
          <h2 className="text-lg font-semibold text-slate-900 mb-4">General</h2>
          <div className="space-y-6">
            <div>
              <Label className="text-slate-700">Panel Name</Label>
              <Input
                defaultValue="Admin Panel"
                className="mt-2 border-slate-200"
              />
            </div>
            <div>
              <Label className="text-slate-700">Admin Email</Label>
              <Input
                type="email"
                defaultValue="admin@example.com"
                className="mt-2 border-slate-200"
              />
            </div>
          </div>
        </Card>

        {/* Notifications */}
        <Card className="p-6 mb-6">
          <h2 className="text-lg font-semibold text-slate-900 mb-4">
            Notifications
          </h2>
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="font-medium text-slate-900">Email Alerts</p>
                <p className="text-sm text-slate-600">
                  Receive important alerts via email
                </p>
              </div>
              <Switch defaultChecked />
            </div>
            <div className="flex items-center justify-between">
              <div>
                <p className="font-medium text-slate-900">Order Notifications</p>
                <p className="text-sm text-slate-600">
                  Get notified when new orders arrive
                </p>
              </div>
              <Switch defaultChecked />
            </div>
            <div className="flex items-center justify-between">
              <div>
                <p className="font-medium text-slate-900">User Activity</p>
                <p className="text-sm text-slate-600">
                  Track user registration and login activity
                </p>
              </div>
              <Switch />
            </div>
          </div>
        </Card>

        {/* Security */}
        <Card className="p-6 mb-6">
          <h2 className="text-lg font-semibold text-slate-900 mb-4">Security</h2>
          <div className="space-y-6">
            <div>
              <Label className="text-slate-700">Current Password</Label>
              <Input
                type="password"
                className="mt-2 border-slate-200"
              />
            </div>
            <div>
              <Label className="text-slate-700">New Password</Label>
              <Input
                type="password"
                className="mt-2 border-slate-200"
              />
            </div>
            <Button className="bg-slate-900 hover:bg-slate-800">
              Update Password
            </Button>
          </div>
        </Card>

        {/* Save Button */}
        <div className="flex gap-3">
          <Button className="bg-slate-900 hover:bg-slate-800">Save Changes</Button>
          <Button variant="outline">Cancel</Button>
        </div>
      </div>
    </main>
  );
}
