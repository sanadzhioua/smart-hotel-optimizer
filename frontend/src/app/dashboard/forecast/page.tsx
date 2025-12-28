'use client'

import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { TrendingUp, Calendar, RefreshCw, Sun } from 'lucide-react'
import { Sidebar, ForecastChart } from '@/components/dashboard'

export default function ForecastPage() {
    const [loading, setLoading] = useState(false)
    const [daysAhead, setDaysAhead] = useState(30)
    const [forecastData, setForecastData] = useState<any[]>([])
    const [mounted, setMounted] = useState(false)

    // Generate forecast data on client only to avoid hydration mismatch
    useEffect(() => {
        setMounted(true)
        const data = []
        const today = new Date()

        for (let i = 0; i < 60; i++) {
            const date = new Date(today)
            date.setDate(date.getDate() + i)

            const isWeekend = date.getDay() === 0 || date.getDay() === 6
            const seed = (date.getDate() + date.getMonth()) / 100
            const baseOccupancy = 0.55 + (isWeekend ? 0.15 : 0) + seed * 0.2

            data.push({
                date: date.toLocaleDateString('fr-FR', { day: '2-digit', month: 'short' }),
                fullDate: date.toISOString().split('T')[0],
                predicted_occupancy: Math.min(0.95, baseOccupancy),
                confidence_lower: Math.max(0.2, baseOccupancy - 0.15),
                confidence_upper: Math.min(1, baseOccupancy + 0.15),
                is_weekend: isWeekend,
                is_holiday: false,
                is_high_season: date.getMonth() >= 5 && date.getMonth() <= 8,
            })
        }
        setForecastData(data)
    }, [])

    const handleRefresh = () => {
        setLoading(true)
        setTimeout(() => setLoading(false), 1500)
    }

    if (!mounted) return null

    const displayData = forecastData.slice(0, daysAhead)
    const avgOccupancy = displayData.length > 0
        ? displayData.reduce((sum, d) => sum + d.predicted_occupancy, 0) / displayData.length
        : 0
    const weekendData = displayData.filter(d => d.is_weekend)
    const weekdayData = displayData.filter(d => !d.is_weekend)
    const weekendAvg = weekendData.length > 0
        ? weekendData.reduce((sum, d) => sum + d.predicted_occupancy, 0) / weekendData.length
        : 0
    const weekdayAvg = weekdayData.length > 0
        ? weekdayData.reduce((sum, d) => sum + d.predicted_occupancy, 0) / weekdayData.length
        : 0

    return (
        <div className="flex min-h-screen bg-dark-950">
            <Sidebar />

            <main className="flex-1 p-6 lg:p-8 overflow-x-hidden">
                <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 mb-8">
                    <div>
                        <h1 className="text-3xl font-bold text-white mb-2">Prévisions d&apos;occupation</h1>
                        <p className="text-gray-400">Anticipez votre taux d&apos;occupation avec l&apos;IA</p>
                    </div>

                    <div className="flex items-center gap-4">
                        <select value={daysAhead} onChange={(e) => setDaysAhead(Number(e.target.value))}
                            className="px-4 py-3 bg-dark-800 border border-dark-700 rounded-xl text-white focus:outline-none focus:border-primary-500">
                            <option value={7}>7 jours</option>
                            <option value={14}>14 jours</option>
                            <option value={30}>30 jours</option>
                            <option value={60}>60 jours</option>
                        </select>

                        <button onClick={handleRefresh} disabled={loading}
                            className="flex items-center gap-2 px-6 py-3 bg-gradient-to-r from-primary-500 to-accent-500 text-white font-medium rounded-xl hover:shadow-lg transition-all disabled:opacity-50">
                            <RefreshCw className={`w-5 h-5 ${loading ? 'animate-spin' : ''}`} />
                            Actualiser
                        </button>
                    </div>
                </motion.div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                    <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }} className="p-6 bg-dark-800 rounded-2xl border border-dark-700">
                        <div className="flex items-center gap-4">
                            <div className="w-12 h-12 rounded-xl bg-primary-500/10 flex items-center justify-center">
                                <TrendingUp className="w-6 h-6 text-primary-400" />
                            </div>
                            <div>
                                <div className="text-2xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-primary-400 to-blue-400">
                                    {(avgOccupancy * 100).toFixed(1)}%
                                </div>
                                <div className="text-sm text-gray-400">Moyenne prévue</div>
                            </div>
                        </div>
                    </motion.div>

                    <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }} className="p-6 bg-dark-800 rounded-2xl border border-dark-700">
                        <div className="flex items-center gap-4">
                            <div className="w-12 h-12 rounded-xl bg-green-500/10 flex items-center justify-center">
                                <Sun className="w-6 h-6 text-green-400" />
                            </div>
                            <div>
                                <div className="text-2xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-green-400 to-emerald-400">
                                    {(weekendAvg * 100).toFixed(1)}%
                                </div>
                                <div className="text-sm text-gray-400">Week-ends</div>
                            </div>
                        </div>
                    </motion.div>

                    <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3 }} className="p-6 bg-dark-800 rounded-2xl border border-dark-700">
                        <div className="flex items-center gap-4">
                            <div className="w-12 h-12 rounded-xl bg-amber-500/10 flex items-center justify-center">
                                <Calendar className="w-6 h-6 text-amber-400" />
                            </div>
                            <div>
                                <div className="text-2xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-amber-400 to-orange-400">
                                    {(weekdayAvg * 100).toFixed(1)}%
                                </div>
                                <div className="text-sm text-gray-400">Semaine</div>
                            </div>
                        </div>
                    </motion.div>
                </div>

                <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.4 }} className="p-6 bg-dark-800 rounded-2xl border border-dark-700 mb-8">
                    <div className="flex items-center justify-between mb-6">
                        <h3 className="text-lg font-semibold text-white">Prévision d&apos;occupation</h3>
                        <div className="flex items-center gap-4 text-sm">
                            <div className="flex items-center gap-2">
                                <div className="w-3 h-3 rounded-full bg-purple-500" />
                                <span className="text-gray-400">Prévision</span>
                            </div>
                        </div>
                    </div>
                    <ForecastChart data={displayData} loading={loading} />
                </motion.div>

                <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.5 }} className="bg-dark-800 rounded-2xl border border-dark-700 overflow-hidden">
                    <div className="p-6 border-b border-dark-700">
                        <h3 className="text-lg font-semibold text-white">Détail par jour</h3>
                    </div>
                    <div className="overflow-x-auto">
                        <table className="w-full">
                            <thead>
                                <tr className="border-b border-dark-700">
                                    <th className="text-left py-4 px-6 text-sm font-medium text-gray-400">Date</th>
                                    <th className="text-left py-4 px-6 text-sm font-medium text-gray-400">Occupation prévue</th>
                                    <th className="text-left py-4 px-6 text-sm font-medium text-gray-400">Indicateurs</th>
                                </tr>
                            </thead>
                            <tbody>
                                {displayData.slice(0, 10).map((day, i) => (
                                    <tr key={i} className="border-b border-dark-700/50 hover:bg-dark-700/30 transition-colors">
                                        <td className="py-4 px-6 font-medium text-white">{day.date}</td>
                                        <td className="py-4 px-6">
                                            <div className="flex items-center gap-3">
                                                <div className="flex-1 h-2 bg-dark-700 rounded-full overflow-hidden max-w-32">
                                                    <div className="h-full bg-gradient-to-r from-primary-500 to-accent-500 rounded-full"
                                                        style={{ width: `${day.predicted_occupancy * 100}%` }} />
                                                </div>
                                                <span className="text-white font-medium">{(day.predicted_occupancy * 100).toFixed(0)}%</span>
                                            </div>
                                        </td>
                                        <td className="py-4 px-6">
                                            <div className="flex items-center gap-2">
                                                {day.is_weekend && <span className="px-2 py-1 bg-green-500/10 text-green-400 text-xs rounded-lg">Week-end</span>}
                                                {day.is_high_season && <span className="px-2 py-1 bg-amber-500/10 text-amber-400 text-xs rounded-lg">Haute saison</span>}
                                            </div>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </motion.div>
            </main>
        </div>
    )
}
