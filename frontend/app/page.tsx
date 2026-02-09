'use client'

import { useRouter } from 'next/navigation'
import Image from 'next/image'

export default function Home() {
  const router = useRouter()

  return (
    <main className="flex min-h-screen flex-col items-center justify-center bg-neutral dark:bg-neutral px-6 py-12 transition-colors duration-300">
      <div className="text-center max-w-4xl mx-auto">
        {/* Logo and App Name */}
        <div className="flex items-center justify-center gap-3 mb-12">
          <div className="relative w-12 h-12 rounded-lg overflow-hidden shadow-lg">
            <Image
              src="https://cdn.dribbble.com/userupload/41830788/file/original-46b42b8c2cd84b68c651bc7a0323e2d3.jpg"
              alt="TodoAI Logo"
              fill
              className="object-cover"
              priority
            />
          </div>
          <h1 className="text-3xl font-bold text-primary">
            TodoAI
          </h1>
        </div>

        {/* Main Slogan */}
        <h2 className="font-display text-5xl md:text-6xl lg:text-7xl font-bold text-cream mb-16 leading-tight">
          Organize your life, your way
        </h2>

        {/* CTA Button */}
        <button
          onClick={() => router.push('/dashboard/chat')}
          className="px-8 py-4 bg-primary text-cream rounded-full text-lg font-semibold hover:scale-105 hover:shadow-2xl transition-all duration-300 focus:outline-none focus:ring-4 focus:ring-primary/50"
        >
          Try the App
        </button>
      </div>
    </main>
  )
}
