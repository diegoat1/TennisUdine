"use client";

import { useState } from "react";
import { useLeaderboard } from "../../lib/queries";
import { PageHeader } from "../../components/PageHeader";

const SURFACES = ["clay", "hard", "grass", "carpet", "other"];

export default function RankingPage() {
  const [city, setCity] = useState("Udine");
  const [surface, setSurface] = useState<string | undefined>();
  const { data: entries, isLoading, isError, error } = useLeaderboard(city, surface);

  return (
    <section className="mt-6 space-y-6">
      <PageHeader
        title="Ranking por ciudad"
        description="Filtra por ciudad y superficie para descubrir a los jugadores mejor posicionados."
      />
      <div className="flex flex-col gap-3 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm md:flex-row md:items-end md:justify-between">
        <label className="flex w-full flex-col gap-1 text-sm md:max-w-xs">
          <span className="font-medium text-slate-700">Ciudad</span>
          <input
            value={city}
            onChange={(e) => setCity(e.target.value)}
            className="rounded-lg border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-100"
          />
        </label>
        <label className="flex w-full flex-col gap-1 text-sm md:max-w-xs">
          <span className="font-medium text-slate-700">Superficie</span>
          <select
            value={surface ?? ""}
            onChange={(e) => setSurface(e.target.value || undefined)}
            className="rounded-lg border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-100"
          >
            <option value="">Todas</option>
            {SURFACES.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>
        </label>
      </div>
      {isLoading && <p>Cargando ranking…</p>}
      {isError && <p className="text-red-600">{error?.message ?? "Error al cargar ranking"}</p>}
      {!isLoading && (entries?.length ?? 0) === 0 && (
        <p className="rounded-2xl border border-dashed border-slate-300 bg-white p-6 text-sm text-slate-600">
          Aún no hay jugadores registrados en esta ciudad.
        </p>
      )}
      {entries && entries.length > 0 && (
        <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
          <table className="min-w-full border-collapse">
            <thead className="bg-slate-100 text-left text-xs uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-4 py-3">#</th>
                <th className="px-4 py-3">Jugador</th>
                <th className="px-4 py-3">Rating</th>
                <th className="px-4 py-3">Partidos</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 text-sm">
              {entries.map((entry, index) => (
                <tr key={entry.user_id} className="hover:bg-slate-50">
                  <td className="px-4 py-3 font-semibold text-slate-700">{index + 1}</td>
                  <td className="px-4 py-3 text-slate-700">
                    {entry.first_name} {entry.last_name}
                  </td>
                  <td className="px-4 py-3 font-semibold text-slate-900">{entry.rating}</td>
                  <td className="px-4 py-3 text-slate-600">{entry.matches_played}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
