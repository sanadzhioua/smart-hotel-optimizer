/**
 * Auth Store using Zustand
 */

import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { authApi } from './api'

interface User {
    id: number
    email: string
    first_name: string
    last_name: string
    role: string
    is_active: boolean
}

interface AuthState {
    user: User | null
    accessToken: string | null
    refreshToken: string | null
    isLoading: boolean
    isAuthenticated: boolean

    login: (email: string, password: string) => Promise<void>
    register: (data: any) => Promise<void>
    logout: () => void
    loadUser: () => Promise<void>
}

export const useAuth = create<AuthState>()(
    persist(
        (set, get) => ({
            user: null,
            accessToken: null,
            refreshToken: null,
            isLoading: false,
            isAuthenticated: false,

            login: async (email: string, password: string) => {
                set({ isLoading: true })
                try {
                    const response = await authApi.login(email, password)

                    localStorage.setItem('access_token', response.access_token)
                    localStorage.setItem('refresh_token', response.refresh_token)

                    set({
                        accessToken: response.access_token,
                        refreshToken: response.refresh_token,
                        isAuthenticated: true,
                    })

                    // Load user data
                    await get().loadUser()
                } finally {
                    set({ isLoading: false })
                }
            },

            register: async (data: any) => {
                set({ isLoading: true })
                try {
                    await authApi.register(data)
                    // Auto login after registration
                    await get().login(data.email, data.password)
                } finally {
                    set({ isLoading: false })
                }
            },

            logout: () => {
                localStorage.removeItem('access_token')
                localStorage.removeItem('refresh_token')
                set({
                    user: null,
                    accessToken: null,
                    refreshToken: null,
                    isAuthenticated: false,
                })
            },

            loadUser: async () => {
                try {
                    const user = await authApi.me()
                    set({ user, isAuthenticated: true })
                } catch {
                    set({ user: null, isAuthenticated: false })
                }
            },
        }),
        {
            name: 'auth-storage',
            partialize: (state) => ({
                accessToken: state.accessToken,
                refreshToken: state.refreshToken,
            }),
        }
    )
)

// Hotel store
interface HotelState {
    selectedHotelId: number | null
    hotels: any[]
    setSelectedHotel: (id: number) => void
    setHotels: (hotels: any[]) => void
}

export const useHotel = create<HotelState>()(
    persist(
        (set) => ({
            selectedHotelId: null,
            hotels: [],
            setSelectedHotel: (id: number) => set({ selectedHotelId: id }),
            setHotels: (hotels: any[]) => set({ hotels }),
        }),
        {
            name: 'hotel-storage',
        }
    )
)
