'use client';

import { Card } from '@/components/ui/card';

interface HeatmapProps {
  data: Record<string, number>;
}

export function ActivityHeatmap({ data }: HeatmapProps) {
  const max = Math.max(...Object.values(data));
  const days = Object.entries(data);

  return (
    <Card className="p-6">
      <h3 className="text-lg font-semibold text-slate-900 mb-6">Activity Heatmap</h3>
      <div className="grid grid-cols-7 gap-4">
        {days.map(([day, value]) => {
          const intensity = (value / max) * 100;
          const bgColor =
            intensity === 0
              ? 'bg-slate-100'
              : intensity < 25
                ? 'bg-slate-200'
                : intensity < 50
                  ? 'bg-slate-300'
                  : intensity < 75
                    ? 'bg-slate-400'
                    : 'bg-slate-600';

          return (
            <div key={day} className="text-center">
              <div className={`${bgColor} rounded-lg h-16 flex items-center justify-center`}>
                <span className="text-sm font-medium text-slate-700">{value}</span>
              </div>
              <p className="text-xs text-slate-600 mt-2">{day}</p>
            </div>
          );
        })}
      </div>
    </Card>
  );
}
