import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import './globals.css'

const inter = Inter({ subsets: ['latin'] })

export const metadata: Metadata = {
    title: 'Smart Hotel Optimizer',
    description: 'Plateforme intelligente d\'optimisation des revenus hôteliers',
    icons: {
        icon: '/favicon.ico',
    },
}

export default function RootLayout({
    children,
}: {
    children: React.ReactNode
}) {
    return (
        <html lang="fr" className="dark">
            <body className={inter.className}>
                {children}
            </body>
        </html>
    )
}
