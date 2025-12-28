'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { Tag, Plus, QrCode, Percent, Copy, Check, ToggleRight, ToggleLeft, TrendingUp, DollarSign } from 'lucide-react'
import { Sidebar } from '@/components/dashboard'

const demoOffers = [
    { id: 1, code: "DIRECT10", name: "Réduction Direct", discount_percent: 10, current_uses: 23, is_active: true },
    { id: 2, code: "EARLY20", name: "Early Bird", discount_percent: 20, current_uses: 8, is_active: true },
    { id: 3, code: "WEEKEND15", name: "Escapade Week-end", discount_percent: 15, current_uses: 45, is_active: true },
    { id: 4, code: "SUMMER25", name: "Offre Été", discount_percent: 25, current_uses: 0, is_active: false },
]

export default function AntiOtaPage() {
    const [offers, setOffers] = useState(demoOffers)
    const [copiedCode, setCopiedCode] = useState<string | null>(null)

    const handleCopyCode = (code: string) => {
        navigator.clipboard.writeText(code)
        setCopiedCode(code)
        setTimeout(() => setCopiedCode(null), 2000)
    }

    const toggleOffer = (id: number) => {
        setOffers(prev => prev.map(o => o.id === id ? { ...o, is_active: !o.is_active } : o))
    }

    return (
        <div className="flex min-h-screen bg-dark-950">
            <Sidebar />
            <main className="flex-1 p-6 lg:p-8">
                <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} className="flex justify-between items-center mb-8">
                    <div>
                        <h1 className="text-3xl font-bold text-white mb-2">Module Anti-OTA</h1>
                        <p className="text-gray-400">Augmentez vos réservations directes</p>
                    </div>
                    <button className="flex items-center gap-2 px-6 py-3 bg-gradient-to-r from-primary-500 to-accent-500 text-white font-medium rounded-xl">
                        <Plus className="w-5 h-5" /> Nouvelle offre
                    </button>
                </motion.div>

                <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
                    <div className="p-6 bg-dark-800 rounded-2xl border border-dark-700">
                        <div className="flex items-center gap-3 mb-3">
                            <div className="w-10 h-10 rounded-xl bg-green-500/10 flex items-center justify-center">
                                <TrendingUp className="w-5 h-5 text-green-400" />
                            </div>
                            <span className="text-gray-400">Directes</span>
                        </div>
                        <div className="text-2xl font-bold text-white">45</div>
                        <div className="text-sm text-green-400">42.3% du total</div>
                    </div>
                    <div className="p-6 bg-dark-800 rounded-2xl border border-dark-700">
                        <div className="flex items-center gap-3 mb-3">
                            <div className="w-10 h-10 rounded-xl bg-amber-500/10 flex items-center justify-center">
                                <DollarSign className="w-5 h-5 text-amber-400" />
                            </div>
                            <span className="text-gray-400">Revenu direct</span>
                        </div>
                        <div className="text-2xl font-bold text-white">75,430 TND</div>
                    </div>
                    <div className="p-6 bg-dark-800 rounded-2xl border border-dark-700">
                        <div className="flex items-center gap-3 mb-3">
                            <div className="w-10 h-10 rounded-xl bg-red-500/10 flex items-center justify-center">
                                <Tag className="w-5 h-5 text-red-400" />
                            </div>
                            <span className="text-gray-400">Commissions OTA</span>
                        </div>
                        <div className="text-2xl font-bold text-red-400">15,437 TND</div>
                    </div>
                    <div className="p-6 bg-gradient-to-br from-green-500/20 to-emerald-500/20 rounded-2xl border border-green-500/30">
                        <div className="flex items-center gap-3 mb-3">
                            <div className="w-10 h-10 rounded-xl bg-green-500/20 flex items-center justify-center">
                                <Percent className="w-5 h-5 text-green-400" />
                            </div>
                            <span className="text-green-300">Économies</span>
                        </div>
                        <div className="text-2xl font-bold text-green-400">15,437 TND</div>
                    </div>
                </div>

                <h3 className="text-lg font-semibold text-white mb-4">Offres promotionnelles</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    {offers.map((offer) => (
                        <div key={offer.id} className={`p-6 rounded-2xl border ${offer.is_active ? 'bg-dark-800 border-dark-700' : 'bg-dark-800/50 border-dark-700/50 opacity-60'}`}>
                            <div className="flex justify-between items-start mb-4">
                                <h4 className="text-lg font-semibold text-white">{offer.name}</h4>
                                <button onClick={() => toggleOffer(offer.id)}>
                                    {offer.is_active ? <ToggleRight className="w-8 h-8 text-green-400" /> : <ToggleLeft className="w-8 h-8 text-gray-400" />}
                                </button>
                            </div>
                            <div className="flex items-center gap-4 mb-4">
                                <div className="flex items-center gap-2 px-3 py-2 bg-dark-700 rounded-lg">
                                    <code className="text-primary-400 font-mono font-bold">{offer.code}</code>
                                    <button onClick={() => handleCopyCode(offer.code)}>
                                        {copiedCode === offer.code ? <Check className="w-4 h-4 text-green-400" /> : <Copy className="w-4 h-4 text-gray-400" />}
                                    </button>
                                </div>
                                <div className="text-2xl font-bold text-green-400">-{offer.discount_percent}%</div>
                            </div>
                            <div className="flex gap-2">
                                <button className="flex-1 flex items-center justify-center gap-2 py-2 bg-dark-700 text-gray-300 rounded-lg hover:bg-dark-600">
                                    <QrCode className="w-4 h-4" /> QR Code
                                </button>
                                <button className="flex-1 py-2 bg-primary-500/10 text-primary-400 rounded-lg hover:bg-primary-500/20">Modifier</button>
                            </div>
                        </div>
                    ))}
                </div>
            </main>
        </div>
    )
}
