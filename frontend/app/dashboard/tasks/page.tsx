'use client'

import { useState, useEffect, useMemo } from 'react'
import { Task } from '@/types/task'
import { tasksApi } from '@/lib/api'
import AddTaskForm from '@/components/tasks/AddTaskForm'
import TaskList from '@/components/tasks/TaskList'
import { toast } from 'sonner'
import { Search } from 'lucide-react'

type FilterType = 'all' | 'active' | 'completed'

export default function TasksPage() {
  const [tasks, setTasks] = useState<Task[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [searchQuery, setSearchQuery] = useState('')
  const [debouncedSearch, setDebouncedSearch] = useState('')
  const [filterType, setFilterType] = useState<FilterType>('all')

  useEffect(() => {
    loadTasks()
  }, [])

  // CRITICAL: Listen for task updates from chatbot
  useEffect(() => {
    const handleTasksUpdated = () => {
      console.log('[TASKS PAGE] Tasks updated event received, reloading...')
      loadTasks()
    }

    window.addEventListener('tasksUpdated', handleTasksUpdated)

    return () => {
      window.removeEventListener('tasksUpdated', handleTasksUpdated)
    }
  }, [])

  // Debounce search query (300ms delay)
  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedSearch(searchQuery)
    }, 300)

    return () => clearTimeout(timer)
  }, [searchQuery])

  const loadTasks = async () => {
    try {
      setIsLoading(true)
      setError(null)
      const data = await tasksApi.getTasks()
      setTasks(data)
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to load tasks'
      setError(errorMessage)
      toast.error(errorMessage)
    } finally {
      setIsLoading(false)
    }
  }

  const handleAddTask = async (title: string) => {
    try {
      const newTask = await tasksApi.createTask({ title })
      setTasks((prev) => [newTask, ...prev])
      toast.success('Task added successfully')
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to add task'
      toast.error(errorMessage)
      throw err
    }
  }

  const handleToggleComplete = async (taskId: string) => {
    try {
      const updatedTask = await tasksApi.toggleComplete(taskId)
      setTasks((prev) =>
        prev.map((task) => (task.id === taskId ? updatedTask : task))
      )
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to update task'
      toast.error(errorMessage)
    }
  }

  const handleDelete = async (taskId: string) => {
    try {
      await tasksApi.deleteTask(taskId)
      setTasks((prev) => prev.filter((task) => task.id !== taskId))
      toast.success('Task deleted')
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to delete task'
      toast.error(errorMessage)
    }
  }

  const handleUpdate = async (taskId: string, title: string) => {
    try {
      const updatedTask = await tasksApi.updateTask(taskId, { title })
      setTasks((prev) =>
        prev.map((task) => (task.id === taskId ? updatedTask : task))
      )
      toast.success('Task updated')
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to update task'
      toast.error(errorMessage)
      throw err
    }
  }

  // Filter and search tasks using useMemo for performance
  const filteredTasks = useMemo(() => {
    let result = tasks

    // Apply completion filter
    if (filterType === 'active') {
      result = result.filter((task) => !task.completed)
    } else if (filterType === 'completed') {
      result = result.filter((task) => task.completed)
    }

    // Apply search filter
    if (debouncedSearch.trim()) {
      const searchLower = debouncedSearch.toLowerCase()
      result = result.filter(
        (task) =>
          task.title.toLowerCase().includes(searchLower) ||
          (task.description && task.description.toLowerCase().includes(searchLower))
      )
    }

    return result
  }, [tasks, filterType, debouncedSearch])

  const handleClearFilters = () => {
    setSearchQuery('')
    setFilterType('all')
  }

  const incompleteTasks = tasks.filter((task) => !task.completed)

  if (isLoading) {
    return (
      <div className="max-w-4xl mx-auto">
        <div className="animate-pulse space-y-4">
          <div className="h-8 bg-neutral/10 dark:bg-cream/10 rounded w-1/3"></div>
          <div className="h-4 bg-neutral/10 dark:bg-cream/10 rounded w-1/2"></div>
          <div className="h-12 bg-neutral/10 dark:bg-cream/10 rounded"></div>
          <div className="space-y-3">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-16 bg-neutral/10 dark:bg-cream/10 rounded"></div>
            ))}
          </div>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="max-w-4xl mx-auto">
        <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg p-4 text-red-800 dark:text-red-400">
          <p className="font-medium">Error loading tasks</p>
          <p className="text-sm mt-1">{error}</p>
          <button
            onClick={loadTasks}
            className="mt-3 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors"
          >
            Retry
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="max-w-4xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-neutral dark:text-cream mb-2">My Tasks</h1>
        <p className="text-neutral/60 dark:text-cream/60">Manage your daily tasks efficiently</p>
      </div>

      <div className="mb-6">
        <AddTaskForm onAdd={handleAddTask} placeholder="Add a new task..." />
      </div>

      {/* Search and Filter Section */}
      <div className="mb-6 space-y-4">
        {/* Search Input */}
        <div className="relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-neutral/40 dark:text-cream/40 w-5 h-5" />
          <input
            type="text"
            placeholder="Search tasks by title or description..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-10 pr-4 py-3 bg-cream/50 dark:bg-neutral/50 border border-neutral/20 dark:border-cream/20 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-all duration-200 text-neutral dark:text-cream placeholder:text-neutral/40 dark:placeholder:text-cream/40"
          />
        </div>

        {/* Filter Buttons */}
        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => setFilterType('all')}
            className={`px-4 py-2 rounded-lg font-medium transition-all duration-200 ${
              filterType === 'all'
                ? 'bg-primary text-cream shadow-md'
                : 'bg-cream/50 dark:bg-neutral/50 text-neutral dark:text-cream border border-neutral/20 dark:border-cream/20 hover:bg-primary/10'
            }`}
          >
            All ({tasks.length})
          </button>
          <button
            onClick={() => setFilterType('active')}
            className={`px-4 py-2 rounded-lg font-medium transition-all duration-200 ${
              filterType === 'active'
                ? 'bg-primary text-cream shadow-md'
                : 'bg-cream/50 dark:bg-neutral/50 text-neutral dark:text-cream border border-neutral/20 dark:border-cream/20 hover:bg-primary/10'
            }`}
          >
            Active ({tasks.filter((t) => !t.completed).length})
          </button>
          <button
            onClick={() => setFilterType('completed')}
            className={`px-4 py-2 rounded-lg font-medium transition-all duration-200 ${
              filterType === 'completed'
                ? 'bg-primary text-cream shadow-md'
                : 'bg-cream/50 dark:bg-neutral/50 text-neutral dark:text-cream border border-neutral/20 dark:border-cream/20 hover:bg-primary/10'
            }`}
          >
            Completed ({tasks.filter((t) => t.completed).length})
          </button>
        </div>
      </div>

      {/* Task List or Empty State */}
      {filteredTasks.length === 0 && (debouncedSearch || filterType !== 'all') ? (
        <div className="text-center py-12 bg-cream/30 dark:bg-neutral/30 rounded-lg border-2 border-dashed border-neutral/20 dark:border-cream/20">
          <p className="text-neutral dark:text-cream text-lg mb-4">No tasks found</p>
          <p className="text-neutral/60 dark:text-cream/60 text-sm mb-4">
            {debouncedSearch
              ? `No tasks match "${debouncedSearch}"`
              : `No ${filterType} tasks`}
          </p>
          <button
            onClick={handleClearFilters}
            className="px-4 py-2 bg-primary text-cream rounded-lg hover:scale-105 hover:shadow-lg transition-all duration-200"
          >
            Clear Filters
          </button>
        </div>
      ) : (
        <TaskList
          tasks={filteredTasks}
          onToggleComplete={handleToggleComplete}
          onDelete={handleDelete}
          onUpdate={handleUpdate}
          emptyMessage="No tasks yet. Add one to get started!"
        />
      )}
    </div>
  )
}
