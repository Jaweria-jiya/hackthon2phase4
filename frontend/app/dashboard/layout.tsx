'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import Header from '@/components/layout/Header'

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode
}) {
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const [isLoading, setIsLoading] = useState(true)
  const [userName, setUserName] = useState('User')
  const [userEmail, setUserEmail] = useState('user@example.com')
  const router = useRouter()

  useEffect(() => {
    // Check authentication
    const token = localStorage.getItem('auth_token')
    const userId = localStorage.getItem('user_id')
    const email = localStorage.getItem('user_email')

    if (!token || !userId) {
      // Not authenticated, redirect to signin
      router.push('/signin')
    } else {
      // Authenticated
      setIsAuthenticated(true)
      if (email) setUserEmail(email)
      // You can fetch user name from API or localStorage if stored
    }

    setIsLoading(false)
  }, [router])

  // Show loading state while checking authentication
  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-cream dark:bg-neutral">
        <div className="text-xl text-neutral dark:text-cream">Loading...</div>
      </div>
    )
  }

  // Don't render content if not authenticated (will redirect)
  if (!isAuthenticated) {
    return null
  }

  return (
    <div className="min-h-screen bg-cream dark:bg-neutral transition-colors duration-300">
      <Header userName={userName} userEmail={userEmail} />
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {children}
      </main>
    </div>
  )
}
