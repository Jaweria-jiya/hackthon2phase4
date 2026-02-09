import SignupForm from '@/components/auth/SignupForm'
import Image from 'next/image'
import Link from 'next/link'

/**
 * Signup Page - Professional account creation page
 *
 * Features:
 * - Centered card layout with cream background
 * - Purple and cream color scheme
 * - Responsive design
 */
export default function SignupPage() {
  return (
    <div className="bg-cream/50 dark:bg-neutral/50 rounded-2xl shadow-2xl p-6 sm:p-8 border border-neutral/10 dark:border-cream/10 max-w-md w-full">
      {/* Logo and Title */}
      <div className="flex flex-col items-center mb-8">
        <div className="relative w-16 h-16 rounded-xl overflow-hidden shadow-lg mb-4">
          <Image
            src="https://cdn.dribbble.com/userupload/41830788/file/original-46b42b8c2cd84b68c651bc7a0323e2d3.jpg"
            alt="TodoAI Logo"
            fill
            className="object-cover"
          />
        </div>
        <h1 className="text-3xl font-bold text-neutral dark:text-cream text-center">
          Create Account
        </h1>
        <p className="text-neutral/60 dark:text-cream/60 text-sm mt-2">
          Start organizing your life with TodoAI
        </p>
      </div>

      <SignupForm />

      <div className="mt-6 text-center">
        <p className="text-sm text-neutral/60 dark:text-cream/60">
          Already have an account?{' '}
          <Link href="/signin" className="text-primary hover:underline font-medium">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  )
}
