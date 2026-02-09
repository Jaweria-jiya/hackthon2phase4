import { ButtonHTMLAttributes, forwardRef } from 'react'
import { cn } from '@/lib/utils'

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary'
  loading?: boolean
}

/**
 * Reusable Button component with variants and loading states
 *
 * Variants:
 * - primary: Purple background with cream text (default)
 * - secondary: Cream background with neutral text
 *
 * Features:
 * - Loading state with text change
 * - Disabled state with reduced opacity
 * - Dark mode support
 * - Smooth transitions and hover effects
 * - Accessible with proper ARIA attributes
 */
const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  (
    {
      className,
      variant = 'primary',
      loading = false,
      disabled,
      children,
      type = 'button',
      ...props
    },
    ref
  ) => {
    const isDisabled = disabled || loading

    return (
      <button
        ref={ref}
        type={type}
        disabled={isDisabled}
        aria-busy={loading}
        className={cn(
          'w-full font-semibold py-3 px-4 rounded-lg',
          'transition-all duration-200',
          'focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2',
          'disabled:opacity-50 disabled:cursor-not-allowed',
          variant === 'primary' && [
            'bg-primary text-cream',
            'hover:bg-primary-dark hover:shadow-lg hover:scale-[1.02]',
            'active:scale-[0.98]',
            'disabled:hover:bg-primary disabled:hover:shadow-none disabled:hover:scale-100',
          ],
          variant === 'secondary' && [
            'bg-cream dark:bg-cream/90 text-neutral dark:text-neutral',
            'border-2 border-neutral/20 dark:border-cream/20',
            'hover:bg-cream-dark dark:hover:bg-cream hover:shadow-lg hover:scale-[1.02]',
            'active:scale-[0.98]',
            'disabled:hover:bg-cream disabled:hover:shadow-none disabled:hover:scale-100',
          ],
          className
        )}
        {...props}
      >
        {loading ? 'Loading...' : children}
      </button>
    )
  }
)

Button.displayName = 'Button'

export default Button
