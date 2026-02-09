'use client'

import { useState, useRef, useEffect } from 'react'
import { useRouter, usePathname } from 'next/navigation'
import Image from 'next/image'
import { Moon, Sun, Bell, ChevronDown } from 'lucide-react'
import { useTheme } from '@/lib/contexts/ThemeContext'

interface HeaderProps {
  userName?: string
  userEmail?: string
}

export default function Header({ userName = 'User', userEmail = 'user@example.com' }: HeaderProps) {
  const router = useRouter()
  const pathname = usePathname()
  const { theme, toggleTheme } = useTheme()
  const [isDropdownOpen, setIsDropdownOpen] = useState(false)
  const dropdownRef = useRef<HTMLDivElement>(null)

  // Close dropdown when clicking outside
  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsDropdownOpen(false)
      }
    }
    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  const handleSignOut = () => {
    localStorage.removeItem('auth_token')
    localStorage.removeItem('user_id')
    localStorage.removeItem('user_email')
    router.push('/signin')
  }

  const isActiveTab = (path: string) => pathname?.startsWith(path)

  return (
    <header className="bg-cream dark:bg-neutral border-b border-neutral/10 dark:border-cream/10 transition-colors duration-300">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Left: Logo and App Name */}
          <div className="flex items-center gap-3">
            <div className="relative w-10 h-10 rounded-lg overflow-hidden shadow-md">
              <Image
                src="https://cdn.dribbble.com/userupload/41830788/file/original-46b42b8c2cd84b68c651bc7a0323e2d3.jpg"
                alt="TodoAI Logo"
                fill
                className="object-cover"
              />
            </div>
            <h1 className="text-xl font-bold text-primary">TodoAI</h1>
          </div>

          {/* Center: Navigation Tabs */}
          <nav className="hidden md:flex items-center gap-1">
            <button
              onClick={() => router.push('/dashboard/chat')}
              className={`px-6 py-2 rounded-lg font-medium transition-all duration-200 ${
                isActiveTab('/dashboard/chat')
                  ? 'bg-primary text-cream shadow-md'
                  : 'text-neutral dark:text-cream hover:bg-primary/10'
              }`}
            >
              Chat
            </button>
            <button
              onClick={() => router.push('/dashboard/tasks')}
              className={`px-6 py-2 rounded-lg font-medium transition-all duration-200 ${
                isActiveTab('/dashboard/tasks') || isActiveTab('/dashboard/today') || isActiveTab('/dashboard/inbox')
                  ? 'bg-primary text-cream shadow-md'
                  : 'text-neutral dark:text-cream hover:bg-primary/10'
              }`}
            >
              Tasks
            </button>
          </nav>

          {/* Right: Actions */}
          <div className="flex items-center gap-4">
            {/* Notification Bell */}
            <button
              className="p-2 rounded-lg text-neutral dark:text-cream hover:bg-primary/10 transition-all duration-200"
              aria-label="Notifications"
            >
              <Bell className="w-5 h-5" />
            </button>

            {/* Theme Toggle */}
            <button
              onClick={toggleTheme}
              className="p-2 rounded-lg text-neutral dark:text-cream hover:bg-primary hover:text-cream transition-all duration-200"
              aria-label="Toggle theme"
            >
              {theme === 'dark' ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
            </button>

            {/* Profile Dropdown */}
            <div className="relative" ref={dropdownRef}>
              <button
                onClick={() => setIsDropdownOpen(!isDropdownOpen)}
                className="flex items-center gap-2 p-1 rounded-lg hover:bg-primary/10 transition-all duration-200"
                aria-label="User menu"
              >
                <div className="w-8 h-8 rounded-full bg-primary flex items-center justify-center text-cream font-semibold">
                  {userName.charAt(0).toUpperCase()}
                </div>
                <ChevronDown className={`w-4 h-4 text-neutral dark:text-cream transition-transform duration-200 ${isDropdownOpen ? 'rotate-180' : ''}`} />
              </button>

              {/* Dropdown Menu */}
              {isDropdownOpen && (
                <div className="absolute right-0 mt-2 w-64 bg-cream dark:bg-neutral border border-neutral/10 dark:border-cream/10 rounded-lg shadow-2xl py-2 z-50 transition-all duration-200">
                  {/* User Info */}
                  <div className="px-4 py-3 border-b border-neutral/10 dark:border-cream/10">
                    <p className="font-semibold text-neutral dark:text-cream">{userName}</p>
                    <p className="text-sm text-neutral/60 dark:text-cream/60">{userEmail}</p>
                  </div>

                  {/* Menu Items */}
                  <button
                    onClick={() => {
                      setIsDropdownOpen(false)
                      router.push('/')
                    }}
                    className="w-full text-left px-4 py-2 text-neutral dark:text-cream hover:bg-primary/10 transition-colors duration-200"
                  >
                    Home Page
                  </button>
                  <button
                    onClick={() => {
                      setIsDropdownOpen(false)
                      router.push('/dashboard/profile')
                    }}
                    className="w-full text-left px-4 py-2 text-neutral dark:text-cream hover:bg-primary/10 transition-colors duration-200"
                  >
                    Profile Settings
                  </button>
                  <button
                    onClick={handleSignOut}
                    className="w-full text-left px-4 py-2 text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-900/20 transition-colors duration-200"
                  >
                    Sign Out
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Mobile Navigation */}
        <nav className="md:hidden flex items-center gap-1 pb-3">
          <button
            onClick={() => router.push('/dashboard/chat')}
            className={`flex-1 px-4 py-2 rounded-lg font-medium transition-all duration-200 ${
              isActiveTab('/dashboard/chat')
                ? 'bg-primary text-cream shadow-md'
                : 'text-neutral dark:text-cream hover:bg-primary/10'
            }`}
          >
            Chat
          </button>
          <button
            onClick={() => router.push('/dashboard/tasks')}
            className={`flex-1 px-4 py-2 rounded-lg font-medium transition-all duration-200 ${
              isActiveTab('/dashboard/tasks') || isActiveTab('/dashboard/today') || isActiveTab('/dashboard/inbox')
                ? 'bg-primary text-cream shadow-md'
                : 'text-neutral dark:text-cream hover:bg-primary/10'
            }`}
          >
            Tasks
          </button>
        </nav>
      </div>
    </header>
  )
}
