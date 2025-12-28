'use client'

import { motion } from 'framer-motion'
import { LucideIcon } from 'lucide-react'
import clsx from 'clsx'

interface StatCardProps {
    title: string
    value: string | number
    subtitle?: string
    icon: LucideIcon
    trend?: number
    color?: 'primary' | 'accent' | 'green' | 'amber' | 'red'
    loading?: boolean
}

const colorClasses = {
    primary: {
        bg: 'bg-primary-500/10',
        text: 'text-primary-400',
        gradient: 'from-primary-500 to-blue-500',
    },
    accent: {
        bg: 'bg-accent-500/10',
        text: 'text-accent-400',
        gradient: 'from-accent-500 to-pink-500',
    },
    green: {
        bg: 'bg-emerald-500/10',
        text: 'text-emerald-400',
        gradient: 'from-emerald-500 to-teal-500',
    },
    amber: {
        bg: 'bg-amber-500/10',
        text: 'text-amber-400',
        gradient: 'from-amber-500 to-orange-500',
    },
    red: {
        bg: 'bg-red-500/10',
        text: 'text-red-400',
        gradient: 'from-red-500 to-pink-500',
    },
}

export default function StatCard({
    title,
    value,
    subtitle,
    icon: Icon,
    trend,
    color = 'primary',
    loading = false
}: StatCardProps) {
    const colors = colorClasses[color]

    if (loading) {
        return (
            <div className="p-6 bg-dark-800 rounded-2xl border border-dark-700 animate-pulse">
                <div className="flex items-start justify-between mb-4">
                    <div className="w-12 h-12 bg-dark-700 rounded-xl" />
                    <div className="w-16 h-5 bg-dark-700 rounded" />
                </div>
                <div className="w-24 h-8 bg-dark-700 rounded mb-2" />
                <div className="w-20 h-4 bg-dark-700 rounded" />
            </div>
        )
    }

    return (
        <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="relative group p-6 bg-dark-800 rounded-2xl border border-dark-700 hover:border-dark-600 transition-all overflow-hidden"
        >
            {/* Gradient background on hover */}
            <div className={clsx(
                'absolute inset-0 opacity-0 group-hover:opacity-5 transition-opacity',
                `bg-gradient-to-br ${colors.gradient}`
            )} />

            <div className="relative">
                <div className="flex items-start justify-between mb-4">
                    <div className={clsx(
                        'w-12 h-12 rounded-xl flex items-center justify-center',
                        colors.bg
                    )}>
                        <Icon className={clsx('w-6 h-6', colors.text)} />
                    </div>

                    {trend !== undefined && (
                        <div className={clsx(
                            'flex items-center gap-1 px-2 py-1 rounded-lg text-xs font-medium',
                            trend >= 0 ? 'bg-emerald-500/10 text-emerald-400' : 'bg-red-500/10 text-red-400'
                        )}>
                            {trend >= 0 ? '↑' : '↓'} {Math.abs(trend)}%
                        </div>
                    )}
                </div>

                <div className={clsx(
                    'text-3xl font-bold mb-1 text-transparent bg-clip-text bg-gradient-to-r',
                    colors.gradient
                )}>
                    {value}
                </div>

                <div className="text-sm text-gray-400">{title}</div>

                {subtitle && (
                    <div className="text-xs text-gray-500 mt-1">{subtitle}</div>
                )}
            </div>
        </motion.div>
    )
}
