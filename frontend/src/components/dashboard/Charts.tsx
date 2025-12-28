'use client'

import {
    AreaChart,
    Area,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    ResponsiveContainer,
    BarChart,
    Bar,
    PieChart,
    Pie,
    Cell,
    Legend,
    LineChart,
    Line,
} from 'recharts'

interface ChartProps {
    data: any[]
    loading?: boolean
}

// Custom tooltip style
const customTooltipStyle = {
    backgroundColor: '#1e293b',
    border: '1px solid #334155',
    borderRadius: '12px',
    padding: '12px',
    color: '#f8fafc',
}

// Occupancy Area Chart
export function OccupancyChart({ data, loading }: ChartProps) {
    if (loading) {
        return (
            <div className="h-80 bg-dark-800 rounded-2xl animate-pulse flex items-center justify-center">
                <div className="text-gray-500">Chargement...</div>
            </div>
        )
    }

    return (
        <div className="h-80 w-full">
            <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={data} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                    <defs>
                        <linearGradient id="occupancyGradient" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="5%" stopColor="#0ea5e9" stopOpacity={0.3} />
                            <stop offset="95%" stopColor="#0ea5e9" stopOpacity={0} />
                        </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                    <XAxis
                        dataKey="date"
                        stroke="#64748b"
                        tick={{ fill: '#94a3b8', fontSize: 12 }}
                    />
                    <YAxis
                        stroke="#64748b"
                        tick={{ fill: '#94a3b8', fontSize: 12 }}
                        tickFormatter={(value) => `${value}%`}
                    />
                    <Tooltip
                        contentStyle={customTooltipStyle}
                        formatter={(value: number) => [`${value.toFixed(1)}%`, 'Occupation']}
                    />
                    <Area
                        type="monotone"
                        dataKey="occupancy_rate"
                        stroke="#0ea5e9"
                        strokeWidth={2}
                        fill="url(#occupancyGradient)"
                    />
                </AreaChart>
            </ResponsiveContainer>
        </div>
    )
}

// Revenue Bar Chart
export function RevenueChart({ data, loading }: ChartProps) {
    if (loading) {
        return (
            <div className="h-80 bg-dark-800 rounded-2xl animate-pulse flex items-center justify-center">
                <div className="text-gray-500">Chargement...</div>
            </div>
        )
    }

    return (
        <div className="h-80 w-full">
            <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                    <XAxis
                        dataKey="date"
                        stroke="#64748b"
                        tick={{ fill: '#94a3b8', fontSize: 12 }}
                    />
                    <YAxis
                        stroke="#64748b"
                        tick={{ fill: '#94a3b8', fontSize: 12 }}
                        tickFormatter={(value) => `${value} TND`}
                    />
                    <Tooltip
                        contentStyle={customTooltipStyle}
                        formatter={(value: number) => [`${value.toFixed(2)} TND`, 'Revenu']}
                    />
                    <Bar
                        dataKey="revenue"
                        fill="url(#revenueGradient)"
                        radius={[4, 4, 0, 0]}
                    />
                    <defs>
                        <linearGradient id="revenueGradient" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="0%" stopColor="#10b981" />
                            <stop offset="100%" stopColor="#059669" />
                        </linearGradient>
                    </defs>
                </BarChart>
            </ResponsiveContainer>
        </div>
    )
}

// Source Distribution Pie Chart
const COLORS = ['#10b981', '#0ea5e9', '#8b5cf6', '#f59e0b', '#ef4444', '#ec4899']

export function SourceDistributionChart({ data, loading }: ChartProps) {
    if (loading) {
        return (
            <div className="h-80 bg-dark-800 rounded-2xl animate-pulse flex items-center justify-center">
                <div className="text-gray-500">Chargement...</div>
            </div>
        )
    }

    return (
        <div className="h-80 w-full">
            <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                    <Pie
                        data={data}
                        cx="50%"
                        cy="50%"
                        innerRadius={60}
                        outerRadius={100}
                        paddingAngle={5}
                        dataKey="percentage"
                        nameKey="source"
                        label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                    >
                        {data.map((entry, index) => (
                            <Cell
                                key={`cell-${index}`}
                                fill={COLORS[index % COLORS.length]}
                                stroke="transparent"
                            />
                        ))}
                    </Pie>
                    <Tooltip
                        contentStyle={customTooltipStyle}
                        formatter={(value: number) => [`${value.toFixed(1)}%`, 'Part']}
                    />
                    <Legend
                        verticalAlign="bottom"
                        wrapperStyle={{ paddingTop: '20px' }}
                    />
                </PieChart>
            </ResponsiveContainer>
        </div>
    )
}

// Forecast Line Chart
export function ForecastChart({ data, loading }: ChartProps) {
    if (loading) {
        return (
            <div className="h-80 bg-dark-800 rounded-2xl animate-pulse flex items-center justify-center">
                <div className="text-gray-500">Chargement...</div>
            </div>
        )
    }

    return (
        <div className="h-80 w-full">
            <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={data} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                    <defs>
                        <linearGradient id="forecastGradient" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.3} />
                            <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0} />
                        </linearGradient>
                        <linearGradient id="confidenceGradient" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="5%" stopColor="#64748b" stopOpacity={0.2} />
                            <stop offset="95%" stopColor="#64748b" stopOpacity={0} />
                        </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                    <XAxis
                        dataKey="date"
                        stroke="#64748b"
                        tick={{ fill: '#94a3b8', fontSize: 12 }}
                    />
                    <YAxis
                        stroke="#64748b"
                        tick={{ fill: '#94a3b8', fontSize: 12 }}
                        tickFormatter={(value) => `${(value * 100).toFixed(0)}%`}
                        domain={[0, 1]}
                    />
                    <Tooltip
                        contentStyle={customTooltipStyle}
                        formatter={(value: number, name: string) => [
                            `${(value * 100).toFixed(1)}%`,
                            name === 'predicted_occupancy' ? 'Prévision' : name
                        ]}
                    />
                    <Area
                        type="monotone"
                        dataKey="confidence_upper"
                        stroke="transparent"
                        fill="url(#confidenceGradient)"
                    />
                    <Area
                        type="monotone"
                        dataKey="confidence_lower"
                        stroke="transparent"
                        fill="#1e293b"
                    />
                    <Area
                        type="monotone"
                        dataKey="predicted_occupancy"
                        stroke="#8b5cf6"
                        strokeWidth={2}
                        fill="url(#forecastGradient)"
                    />
                </AreaChart>
            </ResponsiveContainer>
        </div>
    )
}

// Pricing Comparison Chart
export function PricingChart({ data, loading }: ChartProps) {
    if (loading) {
        return (
            <div className="h-80 bg-dark-800 rounded-2xl animate-pulse flex items-center justify-center">
                <div className="text-gray-500">Chargement...</div>
            </div>
        )
    }

    return (
        <div className="h-80 w-full">
            <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                    <XAxis
                        dataKey="date"
                        stroke="#64748b"
                        tick={{ fill: '#94a3b8', fontSize: 12 }}
                    />
                    <YAxis
                        stroke="#64748b"
                        tick={{ fill: '#94a3b8', fontSize: 12 }}
                        tickFormatter={(value) => `${value} TND`}
                    />
                    <Tooltip
                        contentStyle={customTooltipStyle}
                        formatter={(value: number, name: string) => [
                            `${value.toFixed(2)} TND`,
                            name === 'current_price' ? 'Prix actuel' : 'Prix suggéré'
                        ]}
                    />
                    <Legend />
                    <Line
                        type="monotone"
                        dataKey="current_price"
                        stroke="#64748b"
                        strokeWidth={2}
                        strokeDasharray="5 5"
                        dot={false}
                        name="Prix actuel"
                    />
                    <Line
                        type="monotone"
                        dataKey="suggested_price"
                        stroke="#10b981"
                        strokeWidth={2}
                        dot={false}
                        name="Prix suggéré"
                    />
                </LineChart>
            </ResponsiveContainer>
        </div>
    )
}
