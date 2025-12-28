'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { motion } from 'framer-motion'
import {
    Building2,
    TrendingUp,
    BarChart3,
    DollarSign,
    ArrowRight,
    Zap,
    Target,
    Shield
} from 'lucide-react'

export default function Home() {
    const [mounted, setMounted] = useState(false)

    useEffect(() => {
        setMounted(true)
    }, [])

    if (!mounted) return null

    return (
        <main className="min-h-screen bg-gradient-to-br from-dark-950 via-dark-900 to-dark-950">
            {/* Animated background */}
            <div className="fixed inset-0 overflow-hidden pointer-events-none">
                <div className="absolute -top-40 -right-40 w-80 h-80 bg-primary-500/20 rounded-full blur-3xl animate-pulse-slow" />
                <div className="absolute top-1/2 -left-40 w-96 h-96 bg-accent-500/20 rounded-full blur-3xl animate-pulse-slow" style={{ animationDelay: '1s' }} />
                <div className="absolute -bottom-40 right-1/3 w-80 h-80 bg-primary-400/20 rounded-full blur-3xl animate-pulse-slow" style={{ animationDelay: '2s' }} />
            </div>

            {/* Header */}
            <header className="relative z-10 container mx-auto px-6 py-6">
                <nav className="flex items-center justify-between">
                    <motion.div
                        initial={{ opacity: 0, x: -20 }}
                        animate={{ opacity: 1, x: 0 }}
                        className="flex items-center gap-2"
                    >
                        <Building2 className="w-8 h-8 text-primary-400" />
                        <span className="text-xl font-bold text-white">HotelOptimizer</span>
                    </motion.div>

                    <motion.div
                        initial={{ opacity: 0, x: 20 }}
                        animate={{ opacity: 1, x: 0 }}
                        className="flex items-center gap-4"
                    >
                        <Link
                            href="/login"
                            className="px-4 py-2 text-gray-300 hover:text-white transition-colors"
                        >
                            Connexion
                        </Link>
                        <Link
                            href="/register"
                            className="px-6 py-2 bg-gradient-to-r from-primary-500 to-accent-500 text-white font-medium rounded-full hover:shadow-lg hover:shadow-primary-500/25 transition-all"
                        >
                            Commencer
                        </Link>
                    </motion.div>
                </nav>
            </header>

            {/* Hero Section */}
            <section className="relative z-10 container mx-auto px-6 py-20">
                <div className="text-center max-w-4xl mx-auto">
                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.2 }}
                    >
                        <span className="inline-block px-4 py-1.5 bg-primary-500/10 border border-primary-500/20 text-primary-400 text-sm font-medium rounded-full mb-6">
                            🚀 Solution IA pour hôtels
                        </span>
                    </motion.div>

                    <motion.h1
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.3 }}
                        className="text-5xl md:text-7xl font-bold text-white mb-6 leading-tight"
                    >
                        Optimisez vos{' '}
                        <span className="text-transparent bg-clip-text bg-gradient-to-r from-primary-400 to-accent-400">
                            revenus
                        </span>
                        <br />hôteliers
                    </motion.h1>

                    <motion.p
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.4 }}
                        className="text-xl text-gray-400 mb-10 max-w-2xl mx-auto"
                    >
                        Plateforme intelligente de prévision d'occupation et de tarification dynamique
                        pour les hôtels tunisiens.
                    </motion.p>

                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.5 }}
                        className="flex flex-col sm:flex-row items-center justify-center gap-4"
                    >
                        <Link
                            href="/dashboard"
                            className="group flex items-center gap-2 px-8 py-4 bg-gradient-to-r from-primary-500 to-primary-600 text-white font-semibold rounded-full hover:shadow-xl hover:shadow-primary-500/30 transition-all"
                        >
                            Accéder au Dashboard
                            <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
                        </Link>
                        <Link
                            href="#features"
                            className="px-8 py-4 border border-gray-700 text-gray-300 font-medium rounded-full hover:border-gray-600 hover:text-white transition-all"
                        >
                            Découvrir
                        </Link>
                    </motion.div>
                </div>

                {/* Dashboard Preview */}
                <motion.div
                    initial={{ opacity: 0, y: 40 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.7 }}
                    className="mt-20 relative"
                >
                    <div className="absolute inset-0 bg-gradient-to-t from-dark-950 via-transparent to-transparent z-10 pointer-events-none" />
                    <div className="glass rounded-3xl p-2 shadow-2xl">
                        <div className="bg-dark-900 rounded-2xl overflow-hidden">
                            {/* Mock dashboard header */}
                            <div className="flex items-center gap-2 px-4 py-3 bg-dark-800 border-b border-dark-700">
                                <div className="w-3 h-3 rounded-full bg-red-500" />
                                <div className="w-3 h-3 rounded-full bg-yellow-500" />
                                <div className="w-3 h-3 rounded-full bg-green-500" />
                            </div>
                            {/* Mock content */}
                            <div className="p-6 grid grid-cols-4 gap-4">
                                {[
                                    { label: 'Occupation', value: '78%', color: 'from-green-500 to-emerald-500' },
                                    { label: 'RevPAR', value: '145 TND', color: 'from-primary-500 to-blue-500' },
                                    { label: 'ADR', value: '186 TND', color: 'from-purple-500 to-violet-500' },
                                    { label: 'Direct', value: '42%', color: 'from-amber-500 to-orange-500' },
                                ].map((stat, i) => (
                                    <div
                                        key={i}
                                        className="bg-dark-800 rounded-xl p-4 border border-dark-700"
                                    >
                                        <div className="text-sm text-gray-400 mb-1">{stat.label}</div>
                                        <div className={`text-2xl font-bold text-transparent bg-clip-text bg-gradient-to-r ${stat.color}`}>
                                            {stat.value}
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>
                    </div>
                </motion.div>
            </section>

            {/* Features Section */}
            <section id="features" className="relative z-10 container mx-auto px-6 py-20">
                <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    whileInView={{ opacity: 1, y: 0 }}
                    viewport={{ once: true }}
                    className="text-center mb-16"
                >
                    <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">
                        Fonctionnalités clés
                    </h2>
                    <p className="text-gray-400 max-w-2xl mx-auto">
                        Des outils puissants pour maximiser vos revenus et optimiser votre gestion hôtelière.
                    </p>
                </motion.div>

                <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
                    {[
                        {
                            icon: TrendingUp,
                            title: 'Prévision IA',
                            description: 'Anticipez le taux d\'occupation avec notre IA basée sur Prophet et XGBoost.',
                            color: 'primary'
                        },
                        {
                            icon: DollarSign,
                            title: 'Tarification dynamique',
                            description: 'Ajustez automatiquement vos prix selon la demande et la saisonnalité.',
                            color: 'accent'
                        },
                        {
                            icon: BarChart3,
                            title: 'Dashboard KPIs',
                            description: 'Visualisez RevPAR, ADR, occupation et tendances en temps réel.',
                            color: 'green'
                        },
                        {
                            icon: Target,
                            title: 'Anti-OTA',
                            description: 'Réduisez les commissions avec des offres directes et QR codes.',
                            color: 'amber'
                        }
                    ].map((feature, i) => (
                        <motion.div
                            key={i}
                            initial={{ opacity: 0, y: 20 }}
                            whileInView={{ opacity: 1, y: 0 }}
                            viewport={{ once: true }}
                            transition={{ delay: i * 0.1 }}
                            className="group p-6 bg-dark-800/50 border border-dark-700 rounded-2xl hover:border-primary-500/50 hover:bg-dark-800 transition-all duration-300"
                        >
                            <div className={`w-12 h-12 rounded-xl bg-${feature.color}-500/10 flex items-center justify-center mb-4 group-hover:scale-110 transition-transform`}>
                                <feature.icon className={`w-6 h-6 text-${feature.color}-400`} />
                            </div>
                            <h3 className="text-lg font-semibold text-white mb-2">{feature.title}</h3>
                            <p className="text-gray-400 text-sm">{feature.description}</p>
                        </motion.div>
                    ))}
                </div>
            </section>

            {/* CTA Section */}
            <section className="relative z-10 container mx-auto px-6 py-20">
                <motion.div
                    initial={{ opacity: 0, scale: 0.95 }}
                    whileInView={{ opacity: 1, scale: 1 }}
                    viewport={{ once: true }}
                    className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-primary-600 to-accent-600 p-12 text-center"
                >
                    <div className="absolute inset-0 bg-[url('/grid.svg')] opacity-10" />
                    <h2 className="text-3xl md:text-4xl font-bold text-white mb-4 relative z-10">
                        Prêt à optimiser vos revenus ?
                    </h2>
                    <p className="text-primary-100 mb-8 max-w-xl mx-auto relative z-10">
                        Rejoignez les hôtels qui ont augmenté leur RevPAR de 25% en moyenne.
                    </p>
                    <Link
                        href="/register"
                        className="inline-flex items-center gap-2 px-8 py-4 bg-white text-primary-600 font-semibold rounded-full hover:shadow-xl transition-all relative z-10"
                    >
                        Commencer gratuitement
                        <Zap className="w-5 h-5" />
                    </Link>
                </motion.div>
            </section>

            {/* Footer */}
            <footer className="relative z-10 border-t border-dark-800 py-8">
                <div className="container mx-auto px-6 text-center text-gray-500 text-sm">
                    <p>© 2024 Smart Hotel Optimizer. Conçu pour les hôtels tunisiens.</p>
                </div>
            </footer>
        </main>
    )
}
