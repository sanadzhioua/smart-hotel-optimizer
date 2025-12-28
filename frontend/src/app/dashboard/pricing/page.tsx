'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import {
    DollarSign,
    TrendingUp,
    TrendingDown,
    Zap,
    Check,
    X,
    RefreshCw
} from 'lucide-react'
import { Sidebar, PricingChart } from '@/components/dashboard'

// Demo pricing recommendations
const demoPricingData = [
    {
        room_id: 1,
        room_name: "Chambre Standard",
        current_price: 80,
        suggested_price: 72,
        price_change: -10,
        demand_score: 0.35,
        reason: "Demande faible"
    },
    {
        room_id: 2,
        room_name: "Chambre Double",
        current_price: 120,
        suggested_price: 138,
        price_change: 15,
        demand_score: 0.78,
        reason: "Week-end | Forte demande"
    },
    {
        room_id: 3,
        room_name: "Suite Junior",
        current_price: 200,
        suggested_price: 230,
        price_change: 15,
        demand_score: 0.82,
        reason: "Haute saison | Forte demande"
    },
    {
        room_id: 4,
        room_name: "Chambre Twin",
        current_price: 130,
        suggested_price: 130,
        price_change: 0,
        demand_score: 0.55,
        reason: "Prix optimal"
    },
    {
        room_id: 5,
        room_name: "Suite Familiale",
        current_price: 280,
        suggested_price: 336,
        price_change: 20,
        demand_score: 0.88,
        reason: "Événement local | Très forte demande"
    },
]

// Chart data
const chartData = Array.from({ length: 14 }, (_, i) => {
    const date = new Date()
    date.setDate(date.getDate() + i)
    const basePrice = 120
    const variation = Math.random() * 30 - 10
    return {
        date: date.toLocaleDateString('fr-FR', { day: '2-digit', month: 'short' }),
        current_price: basePrice,
        suggested_price: basePrice + variation,
    }
})

export default function PricingPage() {
    const [loading, setLoading] = useState(false)
    const [appliedPrices, setAppliedPrices] = useState<Set<number>>(new Set())

    const handleApplyPrice = (roomId: number) => {
        setAppliedPrices(prev => new Set([...prev, roomId]))
    }

    const handleApplyAll = () => {
        setLoading(true)
        setTimeout(() => {
            setAppliedPrices(new Set(demoPricingData.map(r => r.room_id)))
            setLoading(false)
        }, 1000)
    }

    const potentialRevenue = demoPricingData.reduce((sum, r) => {
        if (r.price_change > 0) return sum + (r.suggested_price - r.current_price)
        return sum
    }, 0)

    return (
        <div className="flex min-h-screen bg-dark-950">
            <Sidebar />

            <main className="flex-1 p-6 lg:p-8 overflow-x-hidden">
                {/* Header */}
                <motion.div
                    initial={{ opacity: 0, y: -20 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 mb-8"
                >
                    <div>
                        <h1 className="text-3xl font-bold text-white mb-2">Tarification dynamique</h1>
                        <p className="text-gray-400">Optimisez vos prix selon la demande en temps réel</p>
                    </div>

                    <button
                        onClick={handleApplyAll}
                        disabled={loading}
                        className="flex items-center gap-2 px-6 py-3 bg-gradient-to-r from-green-500 to-emerald-500 text-white font-medium rounded-xl hover:shadow-lg hover:shadow-green-500/25 transition-all disabled:opacity-50"
                    >
                        <Zap className={`w-5 h-5 ${loading ? 'animate-pulse' : ''}`} />
                        Appliquer toutes les recommandations
                    </button>
                </motion.div>

                {/* Stats */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        className="p-6 bg-dark-800 rounded-2xl border border-dark-700"
                    >
                        <div className="flex items-center gap-4">
                            <div className="w-12 h-12 rounded-xl bg-green-500/10 flex items-center justify-center">
                                <TrendingUp className="w-6 h-6 text-green-400" />
                            </div>
                            <div>
                                <div className="text-2xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-green-400 to-emerald-400">
                                    +{potentialRevenue.toFixed(0)} TND
                                </div>
                                <div className="text-sm text-gray-400">Revenu potentiel / nuit</div>
                            </div>
                        </div>
                    </motion.div>

                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.1 }}
                        className="p-6 bg-dark-800 rounded-2xl border border-dark-700"
                    >
                        <div className="flex items-center gap-4">
                            <div className="w-12 h-12 rounded-xl bg-primary-500/10 flex items-center justify-center">
                                <DollarSign className="w-6 h-6 text-primary-400" />
                            </div>
                            <div>
                                <div className="text-2xl font-bold text-white">
                                    {demoPricingData.filter(r => r.price_change > 0).length}
                                </div>
                                <div className="text-sm text-gray-400">Hausses suggérées</div>
                            </div>
                        </div>
                    </motion.div>

                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.2 }}
                        className="p-6 bg-dark-800 rounded-2xl border border-dark-700"
                    >
                        <div className="flex items-center gap-4">
                            <div className="w-12 h-12 rounded-xl bg-amber-500/10 flex items-center justify-center">
                                <TrendingDown className="w-6 h-6 text-amber-400" />
                            </div>
                            <div>
                                <div className="text-2xl font-bold text-white">
                                    {demoPricingData.filter(r => r.price_change < 0).length}
                                </div>
                                <div className="text-sm text-gray-400">Baisses suggérées</div>
                            </div>
                        </div>
                    </motion.div>
                </div>

                {/* Chart */}
                <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.3 }}
                    className="p-6 bg-dark-800 rounded-2xl border border-dark-700 mb-8"
                >
                    <h3 className="text-lg font-semibold text-white mb-6">Évolution des prix recommandés</h3>
                    <PricingChart data={chartData} loading={false} />
                </motion.div>

                {/* Pricing Table */}
                <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.4 }}
                    className="bg-dark-800 rounded-2xl border border-dark-700 overflow-hidden"
                >
                    <div className="p-6 border-b border-dark-700">
                        <h3 className="text-lg font-semibold text-white">Recommandations de prix</h3>
                    </div>
                    <div className="overflow-x-auto">
                        <table className="w-full">
                            <thead>
                                <tr className="border-b border-dark-700">
                                    <th className="text-left py-4 px-6 text-sm font-medium text-gray-400">Chambre</th>
                                    <th className="text-left py-4 px-6 text-sm font-medium text-gray-400">Prix actuel</th>
                                    <th className="text-left py-4 px-6 text-sm font-medium text-gray-400">Prix suggéré</th>
                                    <th className="text-left py-4 px-6 text-sm font-medium text-gray-400">Variation</th>
                                    <th className="text-left py-4 px-6 text-sm font-medium text-gray-400">Demande</th>
                                    <th className="text-left py-4 px-6 text-sm font-medium text-gray-400">Raison</th>
                                    <th className="text-right py-4 px-6 text-sm font-medium text-gray-400">Action</th>
                                </tr>
                            </thead>
                            <tbody>
                                {demoPricingData.map((room, i) => (
                                    <motion.tr
                                        key={room.room_id}
                                        initial={{ opacity: 0, x: -20 }}
                                        animate={{ opacity: 1, x: 0 }}
                                        transition={{ delay: 0.1 * i }}
                                        className="border-b border-dark-700/50 hover:bg-dark-700/30 transition-colors"
                                    >
                                        <td className="py-4 px-6">
                                            <div className="font-medium text-white">{room.room_name}</div>
                                        </td>
                                        <td className="py-4 px-6 text-gray-400">
                                            {room.current_price} TND
                                        </td>
                                        <td className="py-4 px-6">
                                            <span className="font-bold text-white">{room.suggested_price} TND</span>
                                        </td>
                                        <td className="py-4 px-6">
                                            <span className={`flex items-center gap-1 font-medium ${room.price_change > 0 ? 'text-green-400' :
                                                    room.price_change < 0 ? 'text-red-400' : 'text-gray-400'
                                                }`}>
                                                {room.price_change > 0 ? <TrendingUp className="w-4 h-4" /> :
                                                    room.price_change < 0 ? <TrendingDown className="w-4 h-4" /> : null}
                                                {room.price_change > 0 ? '+' : ''}{room.price_change}%
                                            </span>
                                        </td>
                                        <td className="py-4 px-6">
                                            <div className="flex items-center gap-2">
                                                <div className="w-20 h-2 bg-dark-700 rounded-full overflow-hidden">
                                                    <div
                                                        className={`h-full rounded-full ${room.demand_score > 0.7 ? 'bg-green-500' :
                                                                room.demand_score > 0.4 ? 'bg-amber-500' : 'bg-red-500'
                                                            }`}
                                                        style={{ width: `${room.demand_score * 100}%` }}
                                                    />
                                                </div>
                                                <span className="text-sm text-gray-400">
                                                    {(room.demand_score * 100).toFixed(0)}%
                                                </span>
                                            </div>
                                        </td>
                                        <td className="py-4 px-6">
                                            <span className="text-sm text-gray-400">{room.reason}</span>
                                        </td>
                                        <td className="py-4 px-6 text-right">
                                            {appliedPrices.has(room.room_id) ? (
                                                <span className="inline-flex items-center gap-1 text-green-400 text-sm">
                                                    <Check className="w-4 h-4" />
                                                    Appliqué
                                                </span>
                                            ) : (
                                                <button
                                                    onClick={() => handleApplyPrice(room.room_id)}
                                                    className="px-4 py-2 bg-primary-500/10 text-primary-400 text-sm font-medium rounded-lg hover:bg-primary-500/20 transition-colors"
                                                >
                                                    Appliquer
                                                </button>
                                            )}
                                        </td>
                                    </motion.tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </motion.div>
            </main>
        </div>
    )
}
