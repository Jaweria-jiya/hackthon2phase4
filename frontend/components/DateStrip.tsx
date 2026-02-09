'use client'

import { useMemo } from 'react'

interface DateStripProps {
  selectedDate: Date | null
  onSelectDate: (date: Date) => void
  tasksMap: Map<string, number>
}

export default function DateStrip({ selectedDate, onSelectDate, tasksMap }: DateStripProps) {
  // Generate 7 days starting from today
  const dates = useMemo(() => {
    const today = new Date()
    today.setHours(0, 0, 0, 0)

    return Array.from({ length: 7 }, (_, i) => {
      const date = new Date(today)
      date.setDate(today.getDate() + i)
      return date
    })
  }, [])

  const isToday = (date: Date) => {
    const today = new Date()
    today.setHours(0, 0, 0, 0)
    return date.getTime() === today.getTime()
  }

  const isSelected = (date: Date) => {
    if (!selectedDate) return false
    const selected = new Date(selectedDate)
    selected.setHours(0, 0, 0, 0)
    return date.getTime() === selected.getTime()
  }

  const getTaskCount = (date: Date) => {
    const dateStr = date.toISOString().split('T')[0]
    return tasksMap.get(dateStr) || 0
  }

  const formatDay = (date: Date) => {
    return date.toLocaleDateString('en-US', { weekday: 'short' })
  }

  const formatDate = (date: Date) => {
    return date.getDate()
  }

  return (
    <div className="mb-6">
      <div className="flex gap-2 overflow-x-auto scrollbar-hide pb-2">
        {dates.map((date, index) => {
          const selected = isSelected(date)
          const today = isToday(date)
          const taskCount = getTaskCount(date)

          return (
            <button
              key={index}
              onClick={() => onSelectDate(date)}
              className={`
                flex-shrink-0 flex flex-col items-center justify-center
                w-16 h-20 rounded-lg
                transition-all duration-200 ease-in-out
                ${selected
                  ? 'bg-primary text-cream shadow-md scale-105'
                  : 'bg-cream/50 dark:bg-neutral/50 text-neutral dark:text-cream hover:bg-cream dark:hover:bg-neutral/70 border border-neutral/10 dark:border-cream/10'
                }
                ${today && !selected ? 'border-2 border-primary' : ''}
              `}
              aria-label={`${formatDay(date)} ${formatDate(date)}, ${taskCount} tasks`}
            >
              <span className={`text-xs font-medium ${selected ? 'text-cream/80' : 'text-neutral/60 dark:text-cream/60'}`}>
                {formatDay(date)}
              </span>
              <span className={`text-2xl font-bold mt-1 ${selected ? 'text-cream' : 'text-neutral dark:text-cream'}`}>
                {formatDate(date)}
              </span>
              {taskCount > 0 && (
                <span className={`
                  text-xs mt-1 px-2 py-0.5 rounded-full
                  ${selected
                    ? 'bg-cream/20 text-cream'
                    : 'bg-primary/10 text-primary'
                  }
                `}>
                  {taskCount}
                </span>
              )}
            </button>
          )
        })}
      </div>
    </div>
  )
}
