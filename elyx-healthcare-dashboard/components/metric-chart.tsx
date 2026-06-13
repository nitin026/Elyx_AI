"use client"

import {
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ReferenceLine,
} from "recharts"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

interface ChartDataPoint {
  month: number
  period: string
  value: number
}

interface MetricChartProps {
  title: string
  data: ChartDataPoint[]
  type: "line" | "bar"
  color: string
  unit: string
  target?: number
  targetLabel?: string
  yAxisDomain?: [number, number]
}

export function MetricChart({ title, data, type, color, unit, target, targetLabel, yAxisDomain }: MetricChartProps) {
  // Transform data to have shorter labels for better display
  const chartData = data.map(item => ({
    ...item,
    shortPeriod: item.period.split(' - ')[0] || `Month ${item.month}` // Use just the date part
  }))
  const CustomTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-white p-3 border border-slate-200 rounded-lg shadow-lg">
          <p className="font-medium text-slate-900">{label}</p>
          <p className="text-sm" style={{ color }}>
            {title}: {payload[0].value}
            {unit}
          </p>
          {target && (
            <p className="text-xs text-slate-500">
              Target: {target}
              {unit}
            </p>
          )}
        </div>
      )
    }
    return null
  }

  return (
    <Card>
      <CardHeader className="pb-4">
        <CardTitle className="text-lg">{title}</CardTitle>
        {target && targetLabel && <p className="text-sm text-slate-600">{targetLabel}</p>}
      </CardHeader>
      <CardContent>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            {type === "line" ? (
              <LineChart data={chartData} margin={{ top: 5, right: 30, left: 20, bottom: 80 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis 
                  dataKey="shortPeriod" 
                  tick={{ fontSize: 10 }} 
                  stroke="#64748b"
                  interval={0}
                  angle={-45}
                  textAnchor="end"
                  height={80}
                />
                <YAxis tick={{ fontSize: 12 }} stroke="#64748b" domain={yAxisDomain} />
                <Tooltip content={<CustomTooltip />} />
                {target && (
                  <ReferenceLine
                    y={target}
                    stroke="#ef4444"
                    strokeDasharray="5 5"
                    label={{ value: `Target: ${target}${unit}`, position: "topRight" }}
                  />
                )}
                <Line
                  type="monotone"
                  dataKey="value"
                  stroke={color}
                  strokeWidth={3}
                  dot={{ fill: color, strokeWidth: 2, r: 4 }}
                  activeDot={{ r: 6, stroke: color, strokeWidth: 2 }}
                />
              </LineChart>
            ) : (
              <BarChart data={chartData} margin={{ top: 5, right: 30, left: 20, bottom: 80 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis 
                  dataKey="shortPeriod" 
                  tick={{ fontSize: 10 }} 
                  stroke="#64748b"
                  interval={0}
                  angle={-45}
                  textAnchor="end"
                  height={80}
                />
                <YAxis tick={{ fontSize: 12 }} stroke="#64748b" domain={yAxisDomain} />
                <Tooltip content={<CustomTooltip />} />
                {target && (
                  <ReferenceLine
                    y={target}
                    stroke="#ef4444"
                    strokeDasharray="5 5"
                    label={{ value: `Target: ${target}${unit}`, position: "topRight" }}
                  />
                )}
                <Bar dataKey="value" fill={color} radius={[4, 4, 0, 0]} />
              </BarChart>
            )}
          </ResponsiveContainer>
        </div>
      </CardContent>
    </Card>
  )
}
