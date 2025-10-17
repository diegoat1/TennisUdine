"use client";

import { useParams } from "next/navigation";
import { useAuth } from "../../../lib/useAuth";
import { useMatchDetail, useCurrentUser, useRatingHistory } from "../../../lib/queries";
import { PageHeader } from "../../../components/PageHeader";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { acceptMatch, confirmMatch, reportMatch } from "../../../lib/api";
import { useState } from "react";

export default function MatchDetailPage() {
  const params = useParams<{ id: string }>();
  const { token, loading: authLoading } = useAuth();
  const matchId = params?.id;
  const { data: match, isLoading, isError, error } = useMatchDetail(token, matchId);
  const { data: currentUser } = useCurrentUser(token);
  const { data: ratingHistory } = useRatingHistory(token, 5);
  const queryClient = useQueryClient();

  const [scoreInput, setScoreInput] = useState("");
  const [winnerInput, setWinnerInput] = useState<number | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  const acceptMutation = useMutation({
    mutationFn: async () => {
      if (!token || !matchId) throw new Error("No autorizado");
      return acceptMatch(token, matchId);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["match", matchId, token] });
    },
    onError: (err: unknown) => {
      setActionError(err instanceof Error ? err.message : "No se pudo aceptar el partido");
    },
  });

  const reportMutation = useMutation({
    mutationFn: async () => {
      if (!token || !matchId || winnerInput === null) throw new Error("Datos incompletos");
      return reportMatch(token, matchId, { winner_id: winnerInput, score: scoreInput });
    },
    onSuccess: () => {
      setScoreInput("");
      setWinnerInput(null);
      queryClient.invalidateQueries({ queryKey: ["match", matchId, token] });
    },
    onError: (err: unknown) => {
      setActionError(err instanceof Error ? err.message : "No se pudo reportar el resultado");
    },
  });

  const confirmMutation = useMutation({
    mutationFn: async () => {
      if (!token || !matchId) throw new Error("No autorizado");
      return confirmMatch(token, matchId);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["match", matchId, token] });
    },
    onError: (err: unknown) => {
      setActionError(err instanceof Error ? err.message : "No se pudo confirmar el partido");
    },
  });

  if (authLoading) {
    return <p>Cargando…</p>;
  }

  if (!token) {
    return (
      <section className="mx-auto mt-8 max-w-lg rounded-2xl border border-slate-200 bg-white p-6 shadow-lg">
        <h2 className="mb-2 text-xl font-semibold text-slate-900">Inicia sesión</h2>
        <p className="text-sm text-slate-600">
          Necesitas iniciar sesión para ver el partido.{" "}
          <a href="/login" className="text-blue-600 underline-offset-4 hover:underline">
            Ir a login
          </a>
        </p>
      </section>
    );
  }

  if (isError) {
    return <p className="text-red-600">{error?.message ?? "Ocurrió un error"} </p>;
  }

  if (isLoading || !match) {
    return <p>Cargando detalle del partido…</p>;
  }

  const currentParticipant = match.participants.find((p) => p.user_id === currentUser?.id);
  const canAccept = match.status === "pending" && currentParticipant && !currentParticipant.has_accepted;
  const canReport =
    match.status === "accepted" && currentParticipant && currentParticipant.has_accepted && match.reported_by_id !== currentUser?.id;
  const canConfirm =
    match.status === "reported" && currentParticipant && !currentParticipant.has_confirmed && match.reported_by_id !== currentUser?.id;
  const opponentOptions = match.participants.map((p) => ({
    value: p.user_id,
    label: `Jugador #${p.user_id}`,
  }));

  return (
    <section className="mt-6 space-y-6">
      <PageHeader
        title={`Partido #${match.id}`}
        description={`Estado: ${match.status.toUpperCase()} · Ciudad: ${match.city}`}
        actions={
          match.winner_id ? (
            <span className="rounded-full bg-green-100 px-3 py-1 text-xs font-medium text-green-700">
              Ganador reportado: #{match.winner_id}
            </span>
          ) : null
        }
      />
      <article className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <ul className="space-y-3 text-sm text-slate-700">
          {match.court_id && (
            <li>
              <span className="font-semibold text-slate-900">Cancha: </span>#{match.court_id}
            </li>
          )}
          {match.scheduled_at && (
            <li>
              <span className="font-semibold text-slate-900">Horario: </span>
              {new Date(match.scheduled_at).toLocaleString()}
            </li>
          )}
          {match.notes && (
            <li>
              <span className="font-semibold text-slate-900">Notas: </span>
              {match.notes}
            </li>
          )}
          {match.reported_score && (
            <li>
              <span className="font-semibold text-slate-900">Marcador: </span>
              {match.reported_score}
            </li>
          )}
        </ul>
        <section className="mt-6 space-y-3">
          <h3 className="text-lg font-semibold text-slate-900">Participantes</h3>
          <div className="grid gap-3 sm:grid-cols-2">
            {match.participants.map((participant) => (
              <article
                key={participant.user_id}
                className="rounded-xl border border-slate-200 bg-slate-50 p-3 text-sm text-slate-700"
              >
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-slate-900">Jugador #{participant.user_id}</span>
                  <span className="text-xs text-slate-500">
                    {participant.has_confirmed ? "Confirmó" : participant.has_accepted ? "Aceptó" : "Pendiente"}
                  </span>
                </div>
                {participant.reported_score && (
                  <p className="mt-2 text-xs text-slate-500">Marcador: {participant.reported_score}</p>
                )}
              </article>
            ))}
          </div>
        </section>
      </article>
      {currentUser?.rating && (
        <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <h3 className="text-lg font-semibold text-slate-900">Mi rating</h3>
          <p className="text-sm text-slate-700">
            Actual:{" "}
            <span className="font-semibold text-slate-900">
              {currentUser.rating.current_rating} ({currentUser.rating.algorithm.toUpperCase()})
            </span>
            {currentUser.rating.updated_at && (
              <span className="ml-2 text-xs text-slate-500">
                Actualizado el {new Date(currentUser.rating.updated_at).toLocaleString()}
              </span>
            )}
          </p>
          {ratingHistory && ratingHistory.length > 0 && (
            <div className="mt-4 space-y-2">
              <p className="text-xs uppercase tracking-wide text-slate-500">Historial reciente</p>
              <ul className="space-y-2 text-sm">
                {ratingHistory.map((entry) => (
                  <li
                    key={entry.id}
                    className="flex items-center justify-between rounded-xl border border-slate-200 bg-slate-50 px-4 py-2"
                  >
                    <span>
                      {new Date(entry.created_at).toLocaleDateString()} ·{" "}
                      {entry.rating_delta >= 0 ? "+" : ""}
                      {entry.rating_delta} → {entry.new_rating}
                    </span>
                    <span className="text-xs text-slate-500">
                      {entry.match_id ? `Match #${entry.match_id}` : entry.algorithm.toUpperCase()}
                    </span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </section>
      )}
      {actionError && <p className="text-sm text-red-600">{actionError}</p>}
      {(canAccept || canReport || canConfirm) && (
        <section className="rounded-2xl border border-blue-100 bg-blue-50 p-6 shadow-sm">
          <h3 className="text-lg font-semibold text-blue-900">Acciones</h3>
          {canAccept && (
            <div className="mt-3">
              <p className="text-sm text-blue-800">Confirma que aceptas la invitación.</p>
              <button
                onClick={() => {
                  setActionError(null);
                  acceptMutation.mutate();
                }}
                className="mt-2 rounded-full bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700"
                disabled={acceptMutation.isPending}
              >
                {acceptMutation.isPending ? "Aceptando…" : "Aceptar partido"}
              </button>
            </div>
          )}
          {canReport && (
            <form
              className="mt-4 space-y-3"
              onSubmit={(event) => {
                event.preventDefault();
                setActionError(null);
                reportMutation.mutate();
              }}
            >
              <p className="text-sm text-blue-800">Reporta el resultado del partido.</p>
              <label className="flex flex-col gap-1 text-sm text-blue-900">
                Ganador
                <select
                  className="rounded-lg border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
                  value={winnerInput ?? ""}
                  onChange={(e) => setWinnerInput(e.target.value ? Number(e.target.value) : null)}
                  required
                >
                  <option value="">Selecciona ganador</option>
                  {opponentOptions.map((option) => (
                    <option key={option.value} value={option.value}>
                      {option.label}
                    </option>
                  ))}
                </select>
              </label>
              <label className="flex flex-col gap-1 text-sm text-blue-900">
                Marcador
                <input
                  className="rounded-lg border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
                  value={scoreInput}
                  onChange={(e) => setScoreInput(e.target.value)}
                  placeholder="6-3 4-6 7-5"
                  required
                />
              </label>
              <button
                type="submit"
                className="rounded-full bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700"
                disabled={reportMutation.isPending}
              >
                {reportMutation.isPending ? "Reportando…" : "Reportar resultado"}
              </button>
            </form>
          )}
          {canConfirm && (
            <div className="mt-3">
              <p className="text-sm text-blue-800">
                Confirma el resultado reportado para cerrar el partido.
              </p>
              <button
                onClick={() => {
                  setActionError(null);
                  confirmMutation.mutate();
                }}
                className="mt-2 rounded-full bg-emerald-600 px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-700"
                disabled={confirmMutation.isPending}
              >
                {confirmMutation.isPending ? "Confirmando…" : "Confirmar resultado"}
              </button>
            </div>
          )}
        </section>
      )}
    </section>
  );
}
