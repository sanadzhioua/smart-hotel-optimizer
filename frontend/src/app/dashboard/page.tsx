'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import {
    Building2,
    TrendingUp,
    DollarSign,
    Percent,
    Calendar,
    Users,
    ArrowUpRight,
    ArrowDownRight,
    BedDouble
} from 'lucide-react'
import { motion } from 'framer-motion'
import { Sidebar, StatCard, OccupancyChart, RevenueChart, SourceDistributionChart } from '@/components/dashboard'
import { useAuth, useHotel } from '@/lib/store'
import { dashboardApi, hotelsApi } from '@/lib/api'

// Demo data for when API is not available
const demoKPIs = {
    total_rooms: 45,
    occupied_rooms: 35,
    occupancy_rate: 77.8,
    average_daily_rate: 186.50,
    revpar: 145.10,
    total_revenue_today: 6527.50,
    total_revenue_month: 178450.00,
    direct_booking_rate: 42.3,
    pending_reservations: 8,
    check_ins_today: 12,
    check_outs_today: 9,
}

const demoOccupancyTrend = Array.from({ length: 30 }, (_, i) => {
    const date = new Date()
    date.setDate(date.getDate() - 30 + i)
    return {
        date: date.toLocaleDateString('fr-FR', { day: '2-digit', month: 'short' }),
        occupancy_rate: 60 + Math.random() * 30,
        revenue: 4000 + Math.random() * 3000,
    }
})

const demoSourceData = [
    { source: 'Direct', percentage: 42.3, revenue: 75430, count: 45 },
    { source: 'Booking.com', percentage: 28.5, revenue: 50820, count: 32 },
    { source: 'Expedia', percentage: 15.2, revenue: 27110, count: 18 },
    { source: 'Airbnb', percentage: 8.5, revenue: 15155, count: 10 },
    { source: 'Autres', percentage: 5.5, revenue: 9810, count: 6 },
]

export default function DashboardPage() {
    const router = useRouter()
    const { user, isAuthenticated, loadUser } = useAuth()
    const { selectedHotelId, hotels, setHotels, setSelectedHotel } = useHotel()

    const [loading, setLoading] = useState(true)
    const [kpis, setKpis] = useState(demoKPIs)
    const [occupancyTrend, setOccupancyTrend] = useState(demoOccupancyTrend)
    const [sourceData, setSourceData] = useState(demoSourceData)

    useEffect(() => {
        const init = async () => {
            try {
                // For demo, use demo data
                setLoading(false)

                // TODO: Uncomment when backend is running
                // await loadUser()
                // const hotelsData = await hotelsApi.list()
                // setHotels(hotelsData)
                // if (hotelsData.length > 0 && !selectedHotelId) {
                //   setSelectedHotel(hotelsData[0].id)
                // }
            } catch (error) {
                console.error('Init error:', error)
                setLoading(false)
            }
        }
        init()
    }, [])

    useEffect(() => {
        const fetchDashboardData = async () => {
            if (!selectedHotelId) return

            try {
                setLoading(true)
                const [kpisData, trendData, sourceData] = await Promise.all([
                    dashboardApi.getKPIs(selectedHotelId),
                    dashboardApi.getOccupancyTrend(selectedHotelId, 30),
                    dashboardApi.getRevenueBySource(selectedHotelId),
                ])

                setKpis(kpisData)
                setOccupancyTrend(trendData.map((d: any) => ({
                    ...d,
                    date: new Date(d.date).toLocaleDateString('fr-FR', { day: '2-digit', month: 'short' })
                })))
                setSourceData(sourceData)
            } catch (error) {
                console.error('Dashboard data error:', error)
                // Keep demo data
            } finally {
                setLoading(false)
            }
        }

        fetchDashboardData()
    }, [selectedHotelId])

    return (
        <div className="flex min-h-screen bg-dark-950">
            <Sidebar />

            <main className="flex-1 p-6 lg:p-8 overflow-x-hidden">
                {/* Header */}
                <motion.div
                    initial={{ opacity: 0, y: -20 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="mb-8"
                >
                    <h1 className="text-3xl font-bold text-white mb-2">
                        Tableau de bord
                    </h1>
                    <p className="text-gray-400">
                        Vue d'ensemble de la performance de votre hôtel
                    </p>
                </motion.div>

                {/* KPI Cards */}
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
                    <StatCard
                        title="Taux d'occupation"
                        value={`${kpis.occupancy_rate.toFixed(1)}%`}
                        subtitle={`${kpis.occupied_rooms}/${kpis.total_rooms} chambres`}
                        icon={Percent}
                        color="primary"
                        trend={5.2}
                        loading={loading}
                    />
                    <StatCard
                        title="RevPAR"
                        value={`${kpis.revpar.toFixed(2)} TND`}
                        subtitle="Revenu par chambre disponible"
                        icon={TrendingUp}
                        color="green"
                        trend={8.7}
                        loading={loading}
                    />
                    <StatCard
                        title="ADR"
                        value={`${kpis.average_daily_rate.toFixed(2)} TND`}
                        subtitle="Prix moyen par nuit"
                        icon={DollarSign}
                        color="accent"
                        trend={3.1}
                        loading={loading}
                    />
                    <StatCard
                        title="Réservations directes"
                        value={`${kpis.direct_booking_rate.toFixed(1)}%`}
                        subtitle="Sans commission OTA"
                        icon={Users}
                        color="amber"
                        trend={12.4}
                        loading={loading}
                    />
                </div>

                {/* Secondary KPIs */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.2 }}
                        className="p-6 bg-dark-800 rounded-2xl border border-dark-700"
                    >
                        <div className="flex items-center gap-4">
                            <div className="w-12 h-12 rounded-xl bg-emerald-500/10 flex items-center justify-center">
                                <DollarSign className="w-6 h-6 text-emerald-400" />
                            </div>
                            <div>
                                <div className="text-2xl font-bold text-white">
                                    {kpis.total_revenue_today.toLocaleString('fr-FR')} TND
                                </div>
                                <div className="text-sm text-gray-400">Revenu aujourd'hui</div>
                            </div>
                        </div>
                    </motion.div>

                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.3 }}
                        className="p-6 bg-dark-800 rounded-2xl border border-dark-700"
                    >
                        <div className="flex items-center gap-4">
                            <div className="w-12 h-12 rounded-xl bg-primary-500/10 flex items-center justify-center">
                                <Calendar className="w-6 h-6 text-primary-400" />
                            </div>
                            <div>
                                <div className="flex items-center gap-3">
                                    <div>
                                        <div className="text-xl font-bold text-white">{kpis.check_ins_today}</div>
                                        <div className="text-xs text-gray-400">Arrivées</div>
                                    </div>
                                    <div className="w-px h-10 bg-dark-600" />
                                    <div>
                                        <div className="text-xl font-bold text-white">{kpis.check_outs_today}</div>
                                        <div className="text-xs text-gray-400">Départs</div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </motion.div>

                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.4 }}
                        className="p-6 bg-dark-800 rounded-2xl border border-dark-700"
                    >
                        <div className="flex items-center gap-4">
                            <div className="w-12 h-12 rounded-xl bg-amber-500/10 flex items-center justify-center">
                                <BedDouble className="w-6 h-6 text-amber-400" />
                            </div>
                            <div>
                                <div className="text-2xl font-bold text-white">{kpis.pending_reservations}</div>
                                <div className="text-sm text-gray-400">Réservations en attente</div>
                            </div>
                        </div>
                    </motion.div>
                </div>

                {/* Charts Section */}
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
                    {/* Occupancy Trend */}
                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.5 }}
                        className="lg:col-span-2 p-6 bg-dark-800 rounded-2xl border border-dark-700"
                    >
                        <h3 className="text-lg font-semibold text-white mb-4">
                            Évolution du taux d'occupation
                        </h3>
                        <OccupancyChart data={occupancyTrend} loading={loading} />
                    </motion.div>

                    {/* Source Distribution */}
                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.6 }}
                        className="p-6 bg-dark-800 rounded-2xl border border-dark-700"
                    >
                        <h3 className="text-lg font-semibold text-white mb-4">
                            Sources de réservation
                        </h3>
                        <SourceDistributionChart data={sourceData} loading={loading} />
                    </motion.div>
                </div>

                {/* Revenue Chart */}
                <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.7 }}
                    className="p-6 bg-dark-800 rounded-2xl border border-dark-700 mb-8"
                >
                    <div className="flex items-center justify-between mb-4">
                        <h3 className="text-lg font-semibold text-white">
                            Revenus quotidiens
                        </h3>
                        <div className="text-2xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-emerald-400 to-teal-400">
                            {kpis.total_revenue_month.toLocaleString('fr-FR')} TND
                            <span className="text-sm text-gray-400 ml-2">ce mois</span>
                        </div>
                    </div>
                    <RevenueChart data={occupancyTrend} loading={loading} />
                </motion.div>

                {/* Quick Actions */}
                <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.8 }}
                    className="grid grid-cols-1 md:grid-cols-3 gap-6"
                >
                    {[
                        { title: 'Générer prévisions', description: '30 jours', href: '/dashboard/forecast', color: 'primary' },
                        { title: 'Appliquer tarification', description: 'Automatique', href: '/dashboard/pricing', color: 'accent' },
                        { title: 'Créer offre directe', description: 'Anti-OTA', href: '/dashboard/anti-ota', color: 'green' },
                    ].map((action, i) => (
                        <a
                            key={i}
                            href={action.href}
                            className={`
                group p-6 rounded-2xl border border-dark-700 
                hover:border-${action.color}-500/50 
                bg-dark-800 hover:bg-dark-800/80
                transition-all
              `}
                        >
                            <div className="flex items-center justify-between">
                                <div>
                                    <div className="text-lg font-semibold text-white group-hover:text-primary-400 transition-colors">
                                        {action.title}
                                    </div>
                                    <div className="text-sm text-gray-400">{action.description}</div>
                                </div>
                                <ArrowUpRight className="w-5 h-5 text-gray-500 group-hover:text-primary-400 transition-colors" />
                            </div>
                        </a>
                    ))}
                </motion.div>
            </main>
        </div>
    )
}
