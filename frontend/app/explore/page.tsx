"use client";

import { useAuth } from "../../lib/useAuth";
import { useMatches, useCurrentUser, useRatingHistory } from "../../lib/queries";
import { PageHeader } from "../../components/PageHeader";

export default function ExplorePage() {
  const { token, loading: authLoading, logout, error: authError } = useAuth();
  const { data: matches, isLoading, isError, error } = useMatches(token);
  const { data: currentUser } = useCurrentUser(token);
  const { data: ratingHistory } = useRatingHistory(token, 3);

  if (authLoading) {
    return <p>Cargando…</p>;
  }

  if (!token) {
    return (
      <section className="mx-auto mt-8 max-w-lg rounded-2xl border border-slate-200 bg-white p-6 shadow-lg">
        <h2 className="mb-2 text-xl font-semibold text-slate-900">Necesitas iniciar sesión</h2>
        <p className="text-sm text-slate-600">
          Ingresa con tu cuenta para ver los partidos disponibles.{" "}
          <a href="/login" className="text-blue-600 underline-offset-4 hover:underline">
            Ir a login
          </a>
        </p>
      </section>
    );
  }

  return (
    <section className="mt-6 space-y-6">
      <PageHeader
        title="Partidos"
        description={
          currentUser?.rating
            ? `Rating actual: ${currentUser.rating.current_rating} (${currentUser.rating.algorithm.toUpperCase()})${
                ratingHistory && ratingHistory.length > 0
                  ? ` · último cambio ${
                      ratingHistory[0].rating_delta >= 0 ? "+" : ""
                    }${ratingHistory[0].rating_delta} el ${new Date(
                      ratingHistory[0].created_at,
                    ).toLocaleDateString()}`
                  : ""
              }`
            : "Consulta las invitaciones y partidos en los que participas."
        }
        actions={
          <button
            onClick={logout}
            className="rounded-full border border-slate-300 px-4 py-2 text-sm font-medium text-slate-600 transition hover:border-slate-400 hover:text-slate-800"
          >
            Salir
          </button>
        }
      />
      {authError && <p className="text-red-600">{authError}</p>}
      {!currentUser?.rating && (
        <div className="rounded-2xl border border-amber-200 bg-amber-50 p-6 text-sm text-amber-900">
          <p className="font-semibold">Aún no configuraste tu rating inicial.</p>
          <p className="mt-1">
            Completa el{" "}
            <a href="/questionnaire" className="font-semibold text-amber-700 underline-offset-4 hover:underline">
              cuestionario inicial
            </a>{" "}
            para obtener mejores sugerencias en matchmaking.
          </p>
        </div>
      )}
      {isLoading && <p>Cargando partidos…</p>}
      {(isError || error) && <p className="text-red-600">{error?.message ?? "Error cargando partidos"}</p>}
      {!isLoading && matches && matches.length === 0 && (
        <p className="rounded-lg border border-dashed border-slate-300 bg-white p-6 text-sm text-slate-600">
          Todavía no tienes partidos. Explora rivales en{" "}
          <a href="/matchmaking" className="font-semibold text-blue-600 underline-offset-4 hover:underline">
            matchmaking
          </a>{" "}
          y envía una invitación.
        </p>
      )}
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        {matches?.map((match) => (
          <article
            key={match.id}
            className="flex h-full flex-col rounded-2xl border border-slate-200 bg-white p-4 shadow-sm transition hover:-translate-y-0.5 hover:shadow-md"
          >
            <header className="flex items-start justify-between">
              <div>
                <h3 className="text-lg font-semibold text-slate-900">Partido #{match.id}</h3>
                <p className="text-xs uppercase tracking-wide text-slate-500">{match.city}</p>
              </div>
              <span className="rounded-full bg-slate-900 px-3 py-1 text-xs uppercase text-white">{match.status}</span>
            </header>
            {match.scheduled_at && (
              <p className="mt-2 text-sm text-slate-600">
                Programado:{" "}
                <span className="font-medium">{new Date(match.scheduled_at).toLocaleString()}</span>
              </p>
            )}
            {match.reported_score && (
              <p className="text-sm font-medium text-slate-800">Marcador reportado: {match.reported_score}</p>
            )}
            {match.winner_id && (
              <p className="text-xs text-slate-500">Ganador: Jugador #{match.winner_id}</p>
            )}
            <a
              href={`/match/${match.id}`}
              className="mt-auto inline-flex items-center justify-center rounded-full bg-blue-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-blue-700"
            >
              Ver detalle
            </a>
          </article>
        ))}
      </div>
    </section>
  );
}
