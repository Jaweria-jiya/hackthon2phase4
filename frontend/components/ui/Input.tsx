import { InputHTMLAttributes, forwardRef } from 'react'
import { cn } from '@/lib/utils'

export interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  error?: string
  label?: string
}

/**
 * Reusable Input component with error states and accessibility
 *
 * Features:
 * - Theme-aware background with purple focus ring
 * - Error state with red border
 * - Accessible with proper ARIA attributes
 * - Supports all standard input props
 * - Dark mode support
 */
const Input = forwardRef<HTMLInputElement, InputProps>(
  ({ className, error, label, id, type = 'text', disabled, ...props }, ref) => {
    const inputId = id || props.name

    return (
      <div className="w-full">
        {label && (
          <label
            htmlFor={inputId}
            className="block text-sm font-medium text-neutral dark:text-cream mb-2"
          >
            {label}
          </label>
        )}
        <input
          id={inputId}
          ref={ref}
          type={type}
          disabled={disabled}
          aria-invalid={error ? 'true' : 'false'}
          aria-describedby={error ? `${inputId}-error` : undefined}
          className={cn(
            'w-full px-4 py-3 bg-cream dark:bg-neutral border rounded-lg',
            'text-neutral dark:text-cream placeholder:text-neutral/40 dark:placeholder:text-cream/40',
            'focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent',
            'transition-all duration-200',
            'disabled:opacity-50 disabled:cursor-not-allowed',
            error
              ? 'border-red-500 focus:ring-red-500'
              : 'border-neutral/20 dark:border-cream/20 hover:border-neutral/30 dark:hover:border-cream/30',
            className
          )}
          {...props}
        />
        {error && (
          <p
            id={`${inputId}-error`}
            className="text-red-600 dark:text-red-400 text-sm mt-1"
            role="alert"
          >
            {error}
          </p>
        )}
      </div>
    )
  }
)

Input.displayName = 'Input'

export default Input
