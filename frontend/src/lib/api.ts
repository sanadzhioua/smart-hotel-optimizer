/**
 * API Client for Smart Hotel Optimizer
 */

import axios from 'axios'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

// Create axios instance
export const api = axios.create({
    baseURL: `${API_BASE_URL}/api/v1`,
    headers: {
        'Content-Type': 'application/json',
    },
})

// Add auth interceptor
api.interceptors.request.use((config) => {
    if (typeof window !== 'undefined') {
        const token = localStorage.getItem('access_token')
        if (token) {
            config.headers.Authorization = `Bearer ${token}`
        }
    }
    return config
})

// Response interceptor for token refresh
api.interceptors.response.use(
    (response) => response,
    async (error) => {
        const originalRequest = error.config

        if (error.response?.status === 401 && !originalRequest._retry) {
            originalRequest._retry = true

            try {
                const refreshToken = localStorage.getItem('refresh_token')
                if (refreshToken) {
                    const response = await axios.post(`${API_BASE_URL}/api/v1/auth/refresh`, {
                        refresh_token: refreshToken,
                    })

                    const { access_token, refresh_token } = response.data
                    localStorage.setItem('access_token', access_token)
                    localStorage.setItem('refresh_token', refresh_token)

                    originalRequest.headers.Authorization = `Bearer ${access_token}`
                    return api(originalRequest)
                }
            } catch (refreshError) {
                // Redirect to login
                localStorage.removeItem('access_token')
                localStorage.removeItem('refresh_token')
                window.location.href = '/login'
            }
        }

        return Promise.reject(error)
    }
)

// Auth API
export const authApi = {
    login: async (email: string, password: string) => {
        const response = await api.post('/auth/login', { email, password })
        return response.data
    },

    register: async (data: {
        email: string
        password: string
        first_name: string
        last_name: string
        phone?: string
    }) => {
        const response = await api.post('/auth/register', data)
        return response.data
    },

    me: async () => {
        const response = await api.get('/auth/me')
        return response.data
    },
}

// Hotels API
export const hotelsApi = {
    list: async () => {
        const response = await api.get('/hotels/')
        return response.data
    },

    get: async (id: number) => {
        const response = await api.get(`/hotels/${id}`)
        return response.data
    },

    create: async (data: any) => {
        const response = await api.post('/hotels/', data)
        return response.data
    },

    update: async (id: number, data: any) => {
        const response = await api.put(`/hotels/${id}`, data)
        return response.data
    },
}

// Dashboard API
export const dashboardApi = {
    getKPIs: async (hotelId: number) => {
        const response = await api.get(`/dashboard/${hotelId}/kpis`)
        return response.data
    },

    getOccupancyTrend: async (hotelId: number, days: number = 30) => {
        const response = await api.get(`/dashboard/${hotelId}/occupancy-trend`, {
            params: { days }
        })
        return response.data
    },

    getRevenueBySource: async (hotelId: number) => {
        const response = await api.get(`/dashboard/${hotelId}/revenue-by-source`)
        return response.data
    },
}

// Forecasting API
export const forecastingApi = {
    generate: async (hotelId: number, daysAhead: number = 30) => {
        const response = await api.post(`/forecasting/${hotelId}/generate`, {
            hotel_id: hotelId,
            days_ahead: daysAhead,
        })
        return response.data
    },

    get: async (hotelId: number, fromDate?: string, toDate?: string) => {
        const response = await api.get(`/forecasting/${hotelId}`, {
            params: { from_date: fromDate, to_date: toDate }
        })
        return response.data
    },
}

// Pricing API
export const pricingApi = {
    getRecommendations: async (hotelId: number, daysAhead: number = 30) => {
        const response = await api.get(`/pricing/${hotelId}/recommendations`, {
            params: { days_ahead: daysAhead }
        })
        return response.data
    },

    applyPrice: async (hotelId: number, roomId: number, date: string, price: number) => {
        const response = await api.post(`/pricing/${hotelId}/apply`, null, {
            params: { room_id: roomId, target_date: date, price }
        })
        return response.data
    },

    autoApply: async (hotelId: number, daysAhead: number) => {
        const response = await api.post(`/pricing/${hotelId}/auto-apply`, null, {
            params: { days_ahead: daysAhead }
        })
        return response.data
    },
}

// Anti-OTA API
export const antiOtaApi = {
    listOffers: async (hotelId: number) => {
        const response = await api.get(`/anti-ota/${hotelId}/offers`)
        return response.data
    },

    createOffer: async (hotelId: number, data: any) => {
        const response = await api.post(`/anti-ota/${hotelId}/offers`, data)
        return response.data
    },

    getStats: async (hotelId: number) => {
        const response = await api.get(`/anti-ota/${hotelId}/stats`)
        return response.data
    },
}

// Reservations API
export const reservationsApi = {
    list: async (hotelId: number, params?: any) => {
        const response = await api.get(`/reservations/hotel/${hotelId}`, { params })
        return response.data
    },

    create: async (data: any) => {
        const response = await api.post('/reservations/', data)
        return response.data
    },

    update: async (id: number, data: any) => {
        const response = await api.put(`/reservations/${id}`, data)
        return response.data
    },
}

// Rooms API
export const roomsApi = {
    list: async (hotelId: number) => {
        const response = await api.get(`/rooms/hotel/${hotelId}`)
        return response.data
    },

    create: async (data: any) => {
        const response = await api.post('/rooms/', data)
        return response.data
    },
}

export default api
