"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "../../lib/useAuth";
import { submitQuestionnaire } from "../../lib/questionnaire";
import { PageHeader } from "../../components/PageHeader";

const OPTIONS = [
  { band: 1, label: "Principiante: Golpes básicos, poca experiencia competitiva." },
  { band: 2, label: "Intermedio bajo: Intercambios básicos, necesita consistencia." },
  { band: 3, label: "Intermedio: Control de golpes y táctica básica." },
  { band: 4, label: "Intermedio alto: Juego consistente, experiencia en competencia." },
  { band: 5, label: "Avanzado: Ritmo alto, estrategia definida, compite regularmente." },
];

export default function QuestionnairePage() {
  const router = useRouter();
  const { token, loading: authLoading } = useAuth();
  const [selectedBand, setSelectedBand] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  if (authLoading) {
    return <p>Cargando…</p>;
  }

  if (!token) {
    return (
      <section className="mx-auto mt-8 max-w-lg rounded border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="mb-2 text-xl font-semibold">Inicia sesión</h2>
        <p>
          Debes iniciar sesión para completar el cuestionario.{" "}
          <a href="/login" className="text-blue-600 hover:underline">
            Ir al login
          </a>
        </p>
      </section>
    );
  }

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    if (!selectedBand) {
      setError("Selecciona una opción para continuar.");
      return;
    }

    setLoading(true);
    setError(null);
    setSuccess(null);
    try {
      const result = await submitQuestionnaire(token, selectedBand);
      setSuccess(`Tu rating inicial es ${result.initial_rating} puntos.`);
      setTimeout(() => {
        router.push("/explore");
      }, 1500);
    } catch (err) {
      setError(err instanceof Error ? err.message : "No se pudo enviar el cuestionario");
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="mt-6 space-y-6">
      <PageHeader
        title="Cuestionario inicial"
        description="Selecciona la opción que mejor describa tu nivel para asignar un rating inicial. Podrás ajustarlo con tus primeros partidos."
      />
      <form
        className="space-y-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"
        onSubmit={handleSubmit}
      >
        {OPTIONS.map((option) => (
          <label
            key={option.band}
            className={`flex cursor-pointer items-start gap-3 rounded border px-3 py-2 ${
              selectedBand === option.band ? "border-blue-600 bg-blue-50" : "border-slate-200 bg-white"
            }`}
          >
            <input
              type="radio"
              name="band"
              value={option.band}
              checked={selectedBand === option.band}
              onChange={() => setSelectedBand(option.band)}
              className="mt-1 h-4 w-4"
            />
            <span className="text-sm text-slate-700">{option.label}</span>
          </label>
        ))}
        <button
          type="submit"
          className="w-full rounded-full bg-blue-600 px-4 py-2 text-white shadow-sm transition hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-200"
          disabled={loading}
        >
          {loading ? "Guardando..." : "Guardar rating inicial"}
        </button>
        {error && <p className="text-sm text-red-600">{error}</p>}
        {success && <p className="text-sm text-green-600">{success}</p>}
      </form>
    </section>
  );
}
