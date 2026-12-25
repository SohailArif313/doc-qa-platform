import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { Toaster } from 'sonner';
import { ClerkProvider } from '@clerk/nextjs'; 


const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Doc QA Platform",
  description: "Unlock Insights from Your PDFs",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <ClerkProvider> {}
      <html lang="en">
        <body className={inter.className}>
        {children}
        <Toaster position="top-center" richColors />
        </body>
      </html>
    </ClerkProvider>
  );
}