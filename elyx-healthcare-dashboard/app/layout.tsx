import type React from "react"
import type { Metadata } from "next"
import { Inter } from "next/font/google"
import { NavigationSidebar } from "@/components/navigation-sidebar"
import { HydrationBoundary } from "@/components/hydration-boundary"
import "./globals.css"

const inter = Inter({
  subsets: ["latin"],
  display: "swap",
  variable: "--font-inter",
})

export const metadata: Metadata = {
  title: "Elyx Life - Ananya's Health Journey",
  description: "Healthcare dashboard showcasing 8-month health transformation",
  generator: "v0.app",
}

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode
}>) {
  return (
    <html lang="en" className={`${inter.variable} antialiased`}>
      <body className="min-h-screen bg-slate-50 font-sans" suppressHydrationWarning={true}>
        <HydrationBoundary>
          <div className="flex h-screen">
            <NavigationSidebar />
            <main className="flex-1 overflow-auto">{children}</main>
          </div>
        </HydrationBoundary>
      </body>
    </html>
  )
}
