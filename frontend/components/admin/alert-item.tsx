'use client';

import { AlertCircle, AlertTriangle, Info } from 'lucide-react';
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert';

interface AlertItemProps {
  type: 'critical' | 'warning' | 'info';
  title: string;
  description: string;
  timestamp: string;
}

export function AlertItem({ type, title, description, timestamp }: AlertItemProps) {
  const iconClass = {
    critical: 'text-red-600',
    warning: 'text-amber-600',
    info: 'text-blue-600',
  };

  const icons = {
    critical: <AlertCircle className={iconClass.critical} />,
    warning: <AlertTriangle className={iconClass.warning} />,
    info: <Info className={iconClass.info} />,
  };

  return (
    <Alert className={type === 'critical' ? 'border-red-200 bg-red-50' : type === 'warning' ? 'border-amber-200 bg-amber-50' : 'border-blue-200 bg-blue-50'}>
      <div className="flex items-start gap-3">
        {icons[type]}
        <div className="flex-1 w-full">
          <AlertTitle>{title}</AlertTitle>
          <AlertDescription className="mt-1">
            {description}
          </AlertDescription>
          <p className="text-xs text-muted-foreground mt-2">
            {new Date(timestamp).toLocaleString()}
          </p>
        </div>
      </div>
    </Alert>
  );
}
