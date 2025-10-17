"use client";

import { FormEvent, useEffect, useMemo, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { useAuth } from "../../../lib/useAuth";
import { createMatch, MatchCreateRequest } from "../../../lib/api";
import { useCourtSuggestions, useCurrentUser } from "../../../lib/queries";
import { PageHeader } from "../../../components/PageHeader";

const SURFACES = ["clay", "hard", "grass", "carpet", "other"];

export default function MatchCreatePage() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const opponentParam = searchParams.get("opponent");
  const opponentId = opponentParam ? Number(opponentParam) : NaN;

  const { token, loading: authLoading, error: authError } = useAuth();
  const { data: currentUser } = useCurrentUser(token);

  const [city, setCity] = useState("");
  const [surface, setSurface] = useState<string | undefined>();
  const [courtId, setCourtId] = useState<number | undefined>();
  const [scheduledAt, setScheduledAt] = useState<string>("");
  const [notes, setNotes] = useState("");
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);
  const [createdMatchId, setCreatedMatchId] = useState<number | null>(null);

  useEffect(() => {
    if (currentUser?.profile?.city && !city) {
      setCity(currentUser.profile.city);
    }
  }, [currentUser, city]);

  const { data: suggestions, isLoading: loadingSuggestions } = useCourtSuggestions(
    token,
    city || currentUser?.profile?.city,
    surface,
    5,
  );

  useEffect(() => {
    if (!courtId && suggestions && suggestions.length > 0) {
      setCourtId(suggestions[0].court_id);
    }
  }, [suggestions, courtId]);

  const opponentLabel = useMemo(() => {
    if (Number.isNaN(opponentId)) {
      return null;
    }
    return `Jugador #${opponentId}`;
  }, [opponentId]);

  if (authLoading) {
    return <p>Cargando…</p>;
  }

  if (!token) {
    return (
      <section className="mx-auto mt-8 max-w-lg rounded-2xl border border-slate-200 bg-white p-6 shadow-lg">
        <h2 className="mb-2 text-xl font-semibold text-slate-900">Inicia sesión</h2>
        <p className="text-sm text-slate-600">
          Debes iniciar sesión para proponer un partido.{" "}
          <a href="/login" className="text-blue-600 underline-offset-4 hover:underline">
            Ir al login
          </a>
        </p>
      </section>
    );
  }

  if (!opponentParam || Number.isNaN(opponentId)) {
    return (
      <section className="mx-auto mt-8 max-w-lg rounded-2xl border border-slate-200 bg-white p-6 shadow-lg">
        <h2 className="mb-2 text-xl font-semibold text-slate-900">Selecciona un oponente</h2>
        <p className="text-sm text-slate-600">
          Para crear un partido, elige un rival desde{" "}
          <a href="/matchmaking" className="text-blue-600 underline-offset-4 hover:underline">
            la sección de matchmaking
          </a>
          .
        </p>
      </section>
    );
  }

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setSubmitError(null);
    setSuccessMessage(null);

    const payload: MatchCreateRequest = {
      opponent_id: opponentId,
      city,
      surface,
      court_id: courtId,
      scheduled_at: scheduledAt ? new Date(scheduledAt).toISOString() : undefined,
      notes: notes || undefined,
    };

    try {
      const created = await createMatch(token, payload);
      setCreatedMatchId(created.id);
      setSuccessMessage("Partido propuesto con éxito. Redirigiendo al detalle…");
      setTimeout(() => {
        router.push(`/match/${created.id}`);
      }, 1500);
    } catch (err) {
      setSubmitError(err instanceof Error ? err.message : "No se pudo crear el partido");
    }
  };

  return (
    <section className="mt-6 space-y-6">
      <PageHeader
        title="Proponer partido"
        description={
          opponentLabel
            ? `Invita a ${opponentLabel} indicando superficie y disponibilidad. Puedes ajustar los detalles más tarde.`
            : undefined
        }
      />
      <form
        className="grid grid-cols-1 gap-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm md:grid-cols-2"
        onSubmit={handleSubmit}
      >
        <div className="md:col-span-2">
          <label className="text-xs uppercase tracking-wide text-slate-500">Oponente</label>
          <p className="text-lg font-semibold text-slate-900">{opponentLabel}</p>
        </div>
        <div className="flex flex-col gap-1">
          <label htmlFor="city" className="text-sm font-medium text-slate-700">
            Ciudad
          </label>
          <input
            id="city"
            value={city}
            onChange={(e) => setCity(e.target.value)}
            className="rounded-lg border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-100"
            required
          />
        </div>
        <div className="flex flex-col gap-1">
          <label htmlFor="surface" className="text-sm font-medium text-slate-700">
            Superficie
          </label>
          <select
            id="surface"
            value={surface ?? ""}
            onChange={(e) => setSurface(e.target.value || undefined)}
            className="rounded-lg border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-100"
          >
            <option value="">Cualquiera</option>
            {SURFACES.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>
        </div>
        <div className="flex flex-col gap-1">
          <label htmlFor="scheduled_at" className="text-sm font-medium text-slate-700">
            Fecha y hora (opcional)
          </label>
          <input
            id="scheduled_at"
            type="datetime-local"
            value={scheduledAt}
            onChange={(e) => setScheduledAt(e.target.value)}
            className="rounded-lg border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-100"
          />
        </div>
        <div className="flex flex-col gap-1 md:col-span-2">
          <label htmlFor="notes" className="text-sm font-medium text-slate-700">
            Notas
          </label>
          <textarea
            id="notes"
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
            rows={3}
            className="rounded-lg border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-100"
            placeholder="Horario preferido, reglas especiales, etc."
          />
        </div>
        <div className="flex flex-col gap-1 md:col-span-2">
          <label htmlFor="court_id" className="flex items-center justify-between text-sm font-medium text-slate-700">
            <span>Canchas sugeridas</span>
            {loadingSuggestions && <span className="text-xs font-normal text-slate-500">Cargando…</span>}
          </label>
          <select
            id="court_id"
            value={courtId ?? ""}
            onChange={(e) => setCourtId(e.target.value ? Number(e.target.value) : undefined)}
            className="rounded-lg border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-100"
          >
            <option value="">Seleccionar más tarde</option>
            {suggestions?.map((court) => (
              <option key={court.court_id} value={court.court_id}>
                {court.name} · {court.surface} · {court.matches_hosted} partidos
              </option>
            ))}
          </select>
        </div>
        <div className="md:col-span-2">
          <button
            type="submit"
            className="w-full rounded-full bg-blue-600 px-4 py-2 text-white shadow-sm transition hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-200"
            disabled={Boolean(successMessage)}
          >
            Crear invitación
          </button>
        </div>
        <div className="md:col-span-2 space-y-2">
          {authError && <p className="text-sm text-red-600">{authError}</p>}
          {submitError && <p className="text-sm text-red-600">{submitError}</p>}
          {successMessage && (
            <p className="text-sm text-green-600">
              {successMessage}
              {createdMatchId && (
                <span>
                  {" "}
                  <a href={`/match/${createdMatchId}`} className="text-blue-600 underline-offset-4 hover:underline">
                    Ver partido
                  </a>
                </span>
              )}
            </p>
          )}
        </div>
      </form>
    </section>
  );
}
