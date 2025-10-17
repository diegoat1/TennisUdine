"use client";

import { useState } from "react";
import { useAuth } from "../../lib/useAuth";
import { useMatchmaking } from "../../lib/queries";
import { PageHeader } from "../../components/PageHeader";

const SURFACES = ["clay", "hard", "grass", "carpet", "other"];

export default function MatchmakingPage() {
  const { token, loading: authLoading } = useAuth();
  const [city, setCity] = useState("Udine");
  const [ratingRange, setRatingRange] = useState(150);
  const [surface, setSurface] = useState<string>();
  const [timeSlot, setTimeSlot] = useState<string>();
  const [excludeRecent, setExcludeRecent] = useState(14);

  const { data: candidates, isLoading, isError, error, refetch } = useMatchmaking(token, {
    city,
    rating_range: ratingRange,
    surface,
    time_slot: timeSlot,
    exclude_recent_days: excludeRecent,
  });

  if (authLoading) {
    return <p>Cargando…</p>;
  }

  if (!token) {
    return (
      <section className="mx-auto mt-8 max-w-lg rounded border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="mb-2 text-xl font-semibold">Inicia sesión para ver sugerencias</h2>
        <p>
          Ingresa con tu cuenta para obtener sugerencias de rivales.{" "}
          <a href="/login" className="text-blue-600 hover:underline">
            Ir a login
          </a>
        </p>
      </section>
    );
  }

  return (
    <section className="mt-6 space-y-6">
      <PageHeader
        title="Matchmaking"
        description="Ajusta filtros para encontrar rivales compatibles según rating, superficie, disponibilidad y frecuencia."
        actions={
          <button
            onClick={() => refetch()}
            className="rounded-full border border-slate-300 px-4 py-2 text-sm font-semibold text-slate-600 transition hover:border-slate-400 hover:text-slate-800"
          >
            Refrescar
          </button>
        }
      />

      <div className="grid gap-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm md:grid-cols-2 lg:grid-cols-4">
        <label className="flex flex-col gap-2 text-sm">
          <span className="font-medium text-slate-700">Ciudad</span>
          <input
            value={city}
            onChange={(e) => setCity(e.target.value)}
            className="rounded-xl border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
          />
        </label>
        <label className="flex flex-col gap-2 text-sm">
          <span className="font-medium text-slate-700">Rango de rating ±</span>
          <input
            type="number"
            min={50}
            max={400}
            step={10}
            value={ratingRange}
            onChange={(e) => setRatingRange(Number(e.target.value))}
            className="rounded-xl border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
          />
        </label>
        <label className="flex flex-col gap-2 text-sm">
          <span className="font-medium text-slate-700">Superficie deseada</span>
          <select
            value={surface ?? ""}
            onChange={(e) => setSurface(e.target.value || undefined)}
            className="rounded-xl border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
          >
            <option value="">Cualquier</option>
            {SURFACES.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>
        </label>
        <label className="flex flex-col gap-2 text-sm">
          <span className="font-medium text-slate-700">Franja horaria</span>
          <input
            value={timeSlot ?? ""}
            onChange={(e) => setTimeSlot(e.target.value || undefined)}
            placeholder="weekday_evenings"
            className="rounded-xl border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
          />
        </label>
        <label className="flex flex-col gap-2 text-sm">
          <span className="font-medium text-slate-700">Excluir oponentes recientes (días)</span>
          <input
            type="number"
            min={0}
            max={90}
            value={excludeRecent}
            onChange={(e) => setExcludeRecent(Number(e.target.value))}
            className="rounded-xl border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
          />
        </label>
      </div>

      {isLoading && <p>Cargando sugerencias…</p>}
      {isError && <p className="text-red-600">{error?.message ?? "Error en matchmaking"}</p>}
      {!isLoading && (candidates?.length ?? 0) === 0 && (
        <p className="rounded-2xl border border-dashed border-slate-300 bg-white p-6 text-sm text-slate-600">
          No encontramos candidatos con los filtros actuales. Ajustá la tolerancia de rating o la disponibilidad.
        </p>
      )}

      <div className="grid gap-4 md:grid-cols-2">
        {candidates?.map((candidate) => (
          <article
            key={candidate.user_id}
            className="flex h-full flex-col rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:-translate-y-0.5 hover:shadow-md"
          >
            <header className="flex items-center justify-between">
              <div>
                <h3 className="text-lg font-semibold text-slate-900">
                  {candidate.first_name} {candidate.last_name}
                </h3>
                <p className="text-xs uppercase tracking-wide text-slate-500">Ciudad: {candidate.city}</p>
              </div>
              <div className="text-right">
                <p className="text-xs text-slate-500">Rating</p>
                <p className="text-xl font-bold text-slate-900">{candidate.rating}</p>
                <p className="text-xs text-slate-500">Diff: ±{candidate.rating_diff}</p>
                {candidate.score !== undefined && (
                  <p className="text-xs font-semibold text-emerald-600">Score: {candidate.score.toFixed(2)}</p>
                )}
              </div>
            </header>
            {candidate.preferred_surfaces && (
              <p className="mt-3 text-sm text-slate-700">
                <span className="font-medium text-slate-900">Superficies:</span> {candidate.preferred_surfaces}
              </p>
            )}
            {candidate.available_time_slots && (
              <p className="mt-1 text-sm text-slate-700">
                <span className="font-medium text-slate-900">Disponibilidad:</span> {candidate.available_time_slots}
              </p>
            )}
            {candidate.last_played_at && (
              <p className="mt-1 text-xs text-slate-500">
                Último enfrentamiento: {new Date(candidate.last_played_at).toLocaleString()}
              </p>
            )}
            <a
              href={`/match/create?opponent=${candidate.user_id}`}
              className="mt-auto inline-flex items-center justify-center rounded-full border border-blue-600 px-4 py-2 text-sm font-semibold text-blue-600 transition hover:bg-blue-50"
            >
              Proponer partido
            </a>
          </article>
        ))}
      </div>
    </section>
  );
}
