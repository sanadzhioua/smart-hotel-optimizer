'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { Settings, Building2, User, Bell, Shield, Palette, Save } from 'lucide-react'
import { Sidebar } from '@/components/dashboard'

export default function SettingsPage() {
    const [hotelName, setHotelName] = useState('Grand Hotel Tunis')
    const [email, setEmail] = useState('contact@grandhotel.tn')
    const [notifications, setNotifications] = useState(true)
    const [saved, setSaved] = useState(false)

    const handleSave = () => {
        setSaved(true)
        setTimeout(() => setSaved(false), 2000)
    }

    return (
        <div className="flex min-h-screen bg-dark-950">
            <Sidebar />
            <main className="flex-1 p-6 lg:p-8">
                <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} className="mb-8">
                    <h1 className="text-3xl font-bold text-white mb-2">Paramètres</h1>
                    <p className="text-gray-400">Configurez votre hôtel et vos préférences</p>
                </motion.div>

                <div className="max-w-2xl space-y-6">
                    {/* Hotel Settings */}
                    <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="p-6 bg-dark-800 rounded-2xl border border-dark-700">
                        <div className="flex items-center gap-3 mb-6">
                            <div className="w-10 h-10 rounded-xl bg-primary-500/10 flex items-center justify-center">
                                <Building2 className="w-5 h-5 text-primary-400" />
                            </div>
                            <h3 className="text-lg font-semibold text-white">Informations de l'hôtel</h3>
                        </div>
                        <div className="space-y-4">
                            <div>
                                <label className="block text-sm text-gray-400 mb-2">Nom de l'hôtel</label>
                                <input type="text" value={hotelName} onChange={(e) => setHotelName(e.target.value)}
                                    className="w-full px-4 py-3 bg-dark-900 border border-dark-600 rounded-xl text-white focus:outline-none focus:border-primary-500" />
                            </div>
                            <div>
                                <label className="block text-sm text-gray-400 mb-2">Email de contact</label>
                                <input type="email" value={email} onChange={(e) => setEmail(e.target.value)}
                                    className="w-full px-4 py-3 bg-dark-900 border border-dark-600 rounded-xl text-white focus:outline-none focus:border-primary-500" />
                            </div>
                        </div>
                    </motion.div>

                    {/* Notifications */}
                    <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }} className="p-6 bg-dark-800 rounded-2xl border border-dark-700">
                        <div className="flex items-center gap-3 mb-6">
                            <div className="w-10 h-10 rounded-xl bg-amber-500/10 flex items-center justify-center">
                                <Bell className="w-5 h-5 text-amber-400" />
                            </div>
                            <h3 className="text-lg font-semibold text-white">Notifications</h3>
                        </div>
                        <div className="flex items-center justify-between">
                            <div>
                                <div className="text-white font-medium">Alertes par email</div>
                                <div className="text-sm text-gray-400">Recevoir les alertes de réservation</div>
                            </div>
                            <button onClick={() => setNotifications(!notifications)}
                                className={`w-12 h-6 rounded-full transition-colors ${notifications ? 'bg-primary-500' : 'bg-dark-600'}`}>
                                <div className={`w-5 h-5 bg-white rounded-full transition-transform ${notifications ? 'translate-x-6' : 'translate-x-0.5'}`} />
                            </button>
                        </div>
                    </motion.div>

                    {/* Save Button */}
                    <motion.button initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}
                        onClick={handleSave}
                        className="w-full flex items-center justify-center gap-2 py-4 bg-gradient-to-r from-primary-500 to-primary-600 text-white font-semibold rounded-xl hover:shadow-lg transition-all">
                        <Save className="w-5 h-5" />
                        {saved ? 'Enregistré !' : 'Enregistrer les modifications'}
                    </motion.button>
                </div>
            </main>
        </div>
    )
}
