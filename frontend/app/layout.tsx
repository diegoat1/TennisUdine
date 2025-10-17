import "./globals.css";
import type { Metadata } from "next";
import { Providers } from "./providers";

export const metadata: Metadata = {
  title: "Tennis Udine",
  description: "Encuentra partidos de tenis en Udine con rating ELO/Glicko-2.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="es">
      <body className="min-h-screen bg-slate-50 text-slate-900">
        <Providers>
          <header className="border-b border-slate-200 bg-white">
            <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-4">
              <h1 className="text-xl font-semibold">Tennis Udine</h1>
              <nav className="flex gap-4 text-sm">
                <a href="/login" className="hover:text-slate-600">
                  Login
                </a>
                <a href="/register" className="hover:text-slate-600">
                  Registrarse
                </a>
                <a href="/explore" className="hover:text-slate-600">
                  Explorar
                </a>
                <a href="/matchmaking" className="hover:text-slate-600">
                  Matchmaking
                </a>
                <a href="/questionnaire" className="hover:text-slate-600">
                  Cuestionario
                </a>
                <a href="/ranking" className="hover:text-slate-600">
                  Ranking
                </a>
              </nav>
            </div>
          </header>
          <main className="mx-auto max-w-5xl px-4 py-6">{children}</main>
        </Providers>
      </body>
    </html>
  );
}
