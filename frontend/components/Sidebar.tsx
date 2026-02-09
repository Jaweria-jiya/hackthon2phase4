'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { Calendar, CheckCircle, Inbox, CalendarDays, MessageSquare } from 'lucide-react'
import UserMenu from './UserMenu'

const navItems = [
  {
    name: 'AI Chat',
    href: '/dashboard/chat',
    icon: MessageSquare,
    highlight: true, // Phase III feature
  },
  {
    name: 'Today',
    href: '/dashboard/today',
    icon: Calendar,
  },
  {
    name: 'Inbox',
    href: '/dashboard/inbox',
    icon: Inbox,
  },
  {
    name: 'Upcoming',
    href: '/dashboard/upcoming',
    icon: CalendarDays,
  },
  {
    name: 'Completed',
    href: '/dashboard/completed',
    icon: CheckCircle,
  },
]

export default function Sidebar() {
  const pathname = usePathname()

  return (
    <aside className="w-64 bg-cream dark:bg-neutral border-r border-neutral/10 dark:border-cream/10 sticky top-0 h-screen flex flex-col p-4">
      <nav className="space-y-1 flex-1">
        {navItems.map((item) => {
          const isActive = pathname === item.href
          const Icon = item.icon

          return (
            <Link
              key={item.name}
              href={item.href}
              className={`
                flex items-center gap-3 px-4 py-3 rounded-lg transition-all duration-300 ease-in-out
                ${
                  isActive
                    ? 'bg-primary text-cream shadow-md'
                    : item.highlight
                    ? 'text-primary hover:bg-primary/10 dark:hover:bg-primary/20 font-semibold border border-primary/20'
                    : 'text-neutral dark:text-cream hover:bg-cream-dark dark:hover:bg-neutral/70'
                }
              `}
            >
              <Icon className="w-5 h-5" />
              <span className="font-medium">{item.name}</span>
              {item.highlight && !isActive && (
                <span className="ml-auto text-xs bg-primary text-cream px-2 py-0.5 rounded-full">
                  NEW
                </span>
              )}
            </Link>
          )
        })}
      </nav>

      {/* User Menu at bottom */}
      <div className="pt-4 border-t border-neutral/10 dark:border-cream/10">
        <UserMenu />
      </div>
    </aside>
  )
}
