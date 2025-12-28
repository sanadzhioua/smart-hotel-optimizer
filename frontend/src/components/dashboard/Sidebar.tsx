'use client'

import { useState } from 'react'
import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { motion, AnimatePresence } from 'framer-motion'
import {
    Building2,
    LayoutDashboard,
    TrendingUp,
    DollarSign,
    Calendar,
    Tag,
    Settings,
    LogOut,
    ChevronLeft,
    Menu,
    X
} from 'lucide-react'
import { useAuth, useHotel } from '@/lib/store'

const navItems = [
    { href: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { href: '/dashboard/forecast', label: 'Prévisions', icon: TrendingUp },
    { href: '/dashboard/pricing', label: 'Tarification', icon: DollarSign },
    { href: '/dashboard/reservations', label: 'Réservations', icon: Calendar },
    { href: '/dashboard/anti-ota', label: 'Anti-OTA', icon: Tag },
    { href: '/dashboard/settings', label: 'Paramètres', icon: Settings },
]

export default function Sidebar() {
    const [collapsed, setCollapsed] = useState(false)
    const [mobileOpen, setMobileOpen] = useState(false)
    const pathname = usePathname()
    const { logout, user } = useAuth()
    const { selectedHotelId, hotels } = useHotel()

    const selectedHotel = hotels.find(h => h.id === selectedHotelId)

    return (
        <>
            {/* Mobile menu button */}
            <button
                onClick={() => setMobileOpen(!mobileOpen)}
                className="lg:hidden fixed top-4 left-4 z-50 p-2 rounded-lg bg-dark-800 text-white"
            >
                {mobileOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
            </button>

            {/* Mobile overlay */}
            <AnimatePresence>
                {mobileOpen && (
                    <motion.div
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        exit={{ opacity: 0 }}
                        className="lg:hidden fixed inset-0 bg-black/50 z-40"
                        onClick={() => setMobileOpen(false)}
                    />
                )}
            </AnimatePresence>

            {/* Sidebar */}
            <motion.aside
                initial={{ x: -300 }}
                animate={{
                    x: mobileOpen || !collapsed ? 0 : -300,
                    width: collapsed ? 80 : 280
                }}
                className={`
          fixed lg:relative left-0 top-0 h-screen z-40
          bg-dark-900 border-r border-dark-700
          flex flex-col transition-all duration-300
          ${mobileOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}
        `}
                style={{ width: collapsed ? 80 : 280 }}
            >
                {/* Logo */}
                <div className="p-4 flex items-center justify-between border-b border-dark-700">
                    <Link href="/dashboard" className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-accent-500 flex items-center justify-center flex-shrink-0">
                            <Building2 className="w-5 h-5 text-white" />
                        </div>
                        {!collapsed && (
                            <motion.span
                                initial={{ opacity: 0 }}
                                animate={{ opacity: 1 }}
                                className="font-bold text-white"
                            >
                                HotelOptimizer
                            </motion.span>
                        )}
                    </Link>
                    <button
                        onClick={() => setCollapsed(!collapsed)}
                        className="hidden lg:block p-1.5 rounded-lg hover:bg-dark-800 text-gray-400 hover:text-white transition-colors"
                    >
                        <ChevronLeft className={`w-5 h-5 transition-transform ${collapsed ? 'rotate-180' : ''}`} />
                    </button>
                </div>

                {/* Hotel selector */}
                {!collapsed && selectedHotel && (
                    <div className="p-4 border-b border-dark-700">
                        <div className="p-3 rounded-xl bg-dark-800/50 border border-dark-700">
                            <div className="text-xs text-gray-500 mb-1">Hôtel sélectionné</div>
                            <div className="text-sm font-medium text-white truncate">{selectedHotel.name}</div>
                            <div className="text-xs text-gray-400">{selectedHotel.city}</div>
                        </div>
                    </div>
                )}

                {/* Navigation */}
                <nav className="flex-1 p-4 space-y-1 overflow-y-auto">
                    {navItems.map((item) => {
                        const isActive = pathname === item.href ||
                            (item.href !== '/dashboard' && pathname.startsWith(item.href))

                        return (
                            <Link
                                key={item.href}
                                href={item.href}
                                className={`
                  flex items-center gap-3 px-4 py-3 rounded-xl transition-all
                  ${isActive
                                        ? 'bg-primary-500/10 text-primary-400 border border-primary-500/20'
                                        : 'text-gray-400 hover:text-white hover:bg-dark-800'
                                    }
                `}
                            >
                                <item.icon className={`w-5 h-5 flex-shrink-0 ${isActive ? 'text-primary-400' : ''}`} />
                                {!collapsed && (
                                    <motion.span
                                        initial={{ opacity: 0 }}
                                        animate={{ opacity: 1 }}
                                        className="font-medium"
                                    >
                                        {item.label}
                                    </motion.span>
                                )}
                            </Link>
                        )
                    })}
                </nav>

                {/* User section */}
                <div className="p-4 border-t border-dark-700">
                    {!collapsed && user && (
                        <div className="p-3 mb-2 rounded-xl bg-dark-800/50">
                            <div className="text-sm font-medium text-white truncate">
                                {user.first_name} {user.last_name}
                            </div>
                            <div className="text-xs text-gray-400 truncate">{user.email}</div>
                        </div>
                    )}
                    <button
                        onClick={logout}
                        className={`
              flex items-center gap-3 w-full px-4 py-3 rounded-xl
              text-gray-400 hover:text-red-400 hover:bg-red-500/10 transition-all
            `}
                    >
                        <LogOut className="w-5 h-5 flex-shrink-0" />
                        {!collapsed && <span className="font-medium">Déconnexion</span>}
                    </button>
                </div>
            </motion.aside>
        </>
    )
}
