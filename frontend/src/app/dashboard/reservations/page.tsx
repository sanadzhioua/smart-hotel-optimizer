'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import {
    Calendar,
    Search,
    Filter,
    Plus,
    User,
    Phone,
    Mail,
    Clock,
    CheckCircle,
    XCircle,
    AlertCircle
} from 'lucide-react'
import { Sidebar } from '@/components/dashboard'

// Demo reservations data
const demoReservations = [
    {
        id: 1,
        guest_name: "Mohamed Ben Ali",
        guest_email: "mohamed@example.com",
        guest_phone: "+216 50 123 456",
        room_name: "Suite Junior",
        check_in: "2024-12-28",
        check_out: "2024-12-31",
        nights: 3,
        total_price: 600,
        status: "checked_in",
        source: "direct"
    },
    {
        id: 2,
        guest_name: "Sophie Martin",
        guest_email: "sophie@example.com",
        guest_phone: "+33 6 12 34 56 78",
        room_name: "Chambre Double",
        check_in: "2024-12-29",
        check_out: "2024-12-30",
        nights: 1,
        total_price: 120,
        status: "confirmed",
        source: "booking"
    },
    {
        id: 3,
        guest_name: "Ahmed Trabelsi",
        guest_email: "ahmed@example.com",
        guest_phone: "+216 22 987 654",
        room_name: "Chambre Standard",
        check_in: "2024-12-30",
        check_out: "2025-01-02",
        nights: 3,
        total_price: 240,
        status: "pending",
        source: "expedia"
    },
    {
        id: 4,
        guest_name: "Marie Dubois",
        guest_email: "marie@example.com",
        guest_phone: "+33 7 65 43 21 00",
        room_name: "Suite Familiale",
        check_in: "2024-12-27",
        check_out: "2024-12-28",
        nights: 1,
        total_price: 280,
        status: "checked_out",
        source: "direct"
    },
]

const statusConfig: Record<string, { label: string; color: string; icon: any }> = {
    pending: { label: "En attente", color: "amber", icon: AlertCircle },
    confirmed: { label: "Confirmée", color: "primary", icon: CheckCircle },
    checked_in: { label: "Arrivé", color: "green", icon: CheckCircle },
    checked_out: { label: "Parti", color: "gray", icon: Clock },
    cancelled: { label: "Annulée", color: "red", icon: XCircle },
}

const sourceLabels: Record<string, string> = {
    direct: "Direct",
    booking: "Booking.com",
    expedia: "Expedia",
    airbnb: "Airbnb",
    phone: "Téléphone",
    walkin: "Walk-in",
}

export default function ReservationsPage() {
    const [searchQuery, setSearchQuery] = useState('')
    const [statusFilter, setStatusFilter] = useState('all')

    const filteredReservations = demoReservations.filter(r => {
        const matchesSearch = r.guest_name.toLowerCase().includes(searchQuery.toLowerCase()) ||
            r.room_name.toLowerCase().includes(searchQuery.toLowerCase())
        const matchesStatus = statusFilter === 'all' || r.status === statusFilter
        return matchesSearch && matchesStatus
    })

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
                        <h1 className="text-3xl font-bold text-white mb-2">Réservations</h1>
                        <p className="text-gray-400">Gérez toutes les réservations de votre hôtel</p>
                    </div>

                    <button className="flex items-center gap-2 px-6 py-3 bg-gradient-to-r from-primary-500 to-primary-600 text-white font-medium rounded-xl hover:shadow-lg hover:shadow-primary-500/25 transition-all">
                        <Plus className="w-5 h-5" />
                        Nouvelle réservation
                    </button>
                </motion.div>

                {/* Filters */}
                <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.1 }}
                    className="flex flex-col md:flex-row gap-4 mb-6"
                >
                    {/* Search */}
                    <div className="relative flex-1">
                        <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-500" />
                        <input
                            type="text"
                            placeholder="Rechercher un client ou une chambre..."
                            value={searchQuery}
                            onChange={(e) => setSearchQuery(e.target.value)}
                            className="w-full pl-12 pr-4 py-3 bg-dark-800 border border-dark-700 rounded-xl text-white placeholder-gray-500 focus:outline-none focus:border-primary-500 transition-colors"
                        />
                    </div>

                    {/* Status Filter */}
                    <div className="flex items-center gap-2 p-1 bg-dark-800 rounded-xl border border-dark-700">
                        {['all', 'pending', 'confirmed', 'checked_in', 'checked_out'].map((status) => (
                            <button
                                key={status}
                                onClick={() => setStatusFilter(status)}
                                className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${statusFilter === status
                                        ? 'bg-primary-500 text-white'
                                        : 'text-gray-400 hover:text-white'
                                    }`}
                            >
                                {status === 'all' ? 'Toutes' : statusConfig[status]?.label}
                            </button>
                        ))}
                    </div>
                </motion.div>

                {/* Reservations Table */}
                <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.2 }}
                    className="bg-dark-800 rounded-2xl border border-dark-700 overflow-hidden"
                >
                    <div className="overflow-x-auto">
                        <table className="w-full">
                            <thead>
                                <tr className="border-b border-dark-700">
                                    <th className="text-left py-4 px-6 text-sm font-medium text-gray-400">Client</th>
                                    <th className="text-left py-4 px-6 text-sm font-medium text-gray-400">Chambre</th>
                                    <th className="text-left py-4 px-6 text-sm font-medium text-gray-400">Dates</th>
                                    <th className="text-left py-4 px-6 text-sm font-medium text-gray-400">Total</th>
                                    <th className="text-left py-4 px-6 text-sm font-medium text-gray-400">Source</th>
                                    <th className="text-left py-4 px-6 text-sm font-medium text-gray-400">Statut</th>
                                </tr>
                            </thead>
                            <tbody>
                                {filteredReservations.map((reservation, i) => {
                                    const status = statusConfig[reservation.status]
                                    const StatusIcon = status?.icon || CheckCircle

                                    return (
                                        <motion.tr
                                            key={reservation.id}
                                            initial={{ opacity: 0, x: -20 }}
                                            animate={{ opacity: 1, x: 0 }}
                                            transition={{ delay: 0.1 * i }}
                                            className="border-b border-dark-700/50 hover:bg-dark-700/30 transition-colors cursor-pointer"
                                        >
                                            <td className="py-4 px-6">
                                                <div className="flex items-center gap-3">
                                                    <div className="w-10 h-10 rounded-full bg-primary-500/10 flex items-center justify-center">
                                                        <User className="w-5 h-5 text-primary-400" />
                                                    </div>
                                                    <div>
                                                        <div className="font-medium text-white">{reservation.guest_name}</div>
                                                        <div className="text-sm text-gray-500">{reservation.guest_email}</div>
                                                    </div>
                                                </div>
                                            </td>
                                            <td className="py-4 px-6">
                                                <div className="text-white">{reservation.room_name}</div>
                                            </td>
                                            <td className="py-4 px-6">
                                                <div className="text-white">{reservation.check_in}</div>
                                                <div className="text-sm text-gray-500">{reservation.nights} nuit(s)</div>
                                            </td>
                                            <td className="py-4 px-6">
                                                <div className="text-white font-medium">{reservation.total_price} TND</div>
                                            </td>
                                            <td className="py-4 px-6">
                                                <span className={`px-3 py-1 rounded-full text-xs font-medium ${reservation.source === 'direct'
                                                        ? 'bg-green-500/10 text-green-400'
                                                        : 'bg-amber-500/10 text-amber-400'
                                                    }`}>
                                                    {sourceLabels[reservation.source]}
                                                </span>
                                            </td>
                                            <td className="py-4 px-6">
                                                <div className={`flex items-center gap-2 text-${status?.color}-400`}>
                                                    <StatusIcon className="w-4 h-4" />
                                                    <span className="text-sm font-medium">{status?.label}</span>
                                                </div>
                                            </td>
                                        </motion.tr>
                                    )
                                })}
                            </tbody>
                        </table>
                    </div>

                    {filteredReservations.length === 0 && (
                        <div className="py-12 text-center text-gray-500">
                            Aucune réservation trouvée
                        </div>
                    )}
                </motion.div>
            </main>
        </div>
    )
}
