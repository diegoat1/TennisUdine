"use client";

import { FormEvent, useState } from "react";
import { useAuth } from "../../lib/useAuth";

export default function LoginPage() {
  const { login, loading, error, token } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState<string | null>(null);

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    await login(email, password);
    setMessage("Login exitoso, redirige a /explore o /ranking.");
  };

  return (
    <section className="mx-auto mt-10 w-full max-w-lg space-y-6 rounded-3xl border border-slate-200 bg-white p-8 shadow-sm">
      <header className="space-y-1 text-center">
        <h2 className="text-2xl font-semibold text-slate-900">Iniciar sesión</h2>
        <p className="text-sm text-slate-600">
          Accedé a tus partidos, confirmaciones y ranking personal.
        </p>
      </header>
      <form className="space-y-4" onSubmit={handleSubmit}>
        <div className="flex flex-col gap-2">
          <label htmlFor="email" className="text-sm font-medium text-slate-700">
            Email
          </label>
          <input
            id="email"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="rounded-xl border border-slate-300 px-4 py-2.5 text-sm shadow-sm transition focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
            placeholder="persona@mail.com"
            required
            autoComplete="email"
          />
        </div>
        <div className="flex flex-col gap-2">
          <label htmlFor="password" className="text-sm font-medium text-slate-700">
            Contraseña
          </label>
          <input
            id="password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="rounded-xl border border-slate-300 px-4 py-2.5 text-sm shadow-sm transition focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
            placeholder="••••••••"
            required
            autoComplete="current-password"
          />
        </div>
        <button
          type="submit"
          className="w-full rounded-full bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-200"
          disabled={loading}
        >
          {loading ? "Ingresando..." : "Ingresar"}
        </button>
        {error && <p className="text-sm text-red-600">{error}</p>}
        {message && token && <p className="text-sm text-green-600">{message}</p>}
      </form>
      <p className="text-center text-sm text-slate-600">
        ¿No tenés cuenta?{" "}
        <a className="font-semibold text-blue-600 underline-offset-4 hover:underline" href="/register">
          Registrate gratis
        </a>
      </p>
    </section>
  );
}
