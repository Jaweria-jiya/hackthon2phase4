import LoginForm from '@/components/auth/LoginForm'
import Image from 'next/image'
import Link from 'next/link'

interface SigninPageProps {
  searchParams: { expired?: string; registered?: string }
}

/**
 * Signin Page - Professional login page
 *
 * Features:
 * - Centered card layout with cream background
 * - Purple and cream color scheme
 * - Query param support for expired and registered messages
 * - Responsive design
 */
export default function SigninPage({ searchParams }: SigninPageProps) {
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
          Welcome Back
        </h1>
        <p className="text-neutral/60 dark:text-cream/60 text-sm mt-2">
          Sign in to continue to TodoAI
        </p>
      </div>

      {searchParams.expired && (
        <div className="mb-6 p-3 bg-yellow-50 dark:bg-yellow-900/20 border border-yellow-200 dark:border-yellow-800 text-yellow-800 dark:text-yellow-400 rounded-lg text-sm">
          Your session has expired. Please sign in again.
        </div>
      )}

      {searchParams.registered && (
        <div className="mb-6 p-3 bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 text-green-800 dark:text-green-400 rounded-lg text-sm">
          Account created successfully! Please sign in.
        </div>
      )}

      <LoginForm />

      <div className="mt-6 text-center">
        <p className="text-sm text-neutral/60 dark:text-cream/60">
          Don&apos;t have an account?{' '}
          <Link href="/signup" className="text-primary hover:underline font-medium">
            Sign up
          </Link>
        </p>
      </div>
    </div>
  )
}
