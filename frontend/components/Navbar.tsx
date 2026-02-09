'use client'

import Link from 'next/link'

export default function Navbar() {
  return (
    <nav className="bg-cream/50 dark:bg-neutral/50 border-b border-neutral/10 dark:border-cream/10 shadow-sm">
      <div className="max-w-full px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo/Brand */}
          <Link
            href="/dashboard/chat"
            className="text-2xl font-bold text-neutral dark:text-cream hover:opacity-70 transition-all duration-300 ease-in-out"
          >
            TodoAI
          </Link>
        </div>
      </div>
    </nav>
  )
}
