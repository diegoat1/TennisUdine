"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "../../lib/useAuth";

const HAND_OPTIONS = [
  { value: "right", label: "Diestro" },
  { value: "left", label: "Zurdo" },
  { value: "ambidextrous", label: "Ambidiestro" },
];

export default function RegisterPage() {
  const router = useRouter();
  const { register, loading, error } = useAuth();
  const [formState, setFormState] = useState({
    email: "",
    password: "",
    first_name: "",
    last_name: "",
    city: "Udine",
    playing_hand: "right",
    preferred_surfaces: "",
    available_time_slots: "",
    initial_rating: 1200,
    notify_matchmaking: true,
  });
  const [success, setSuccess] = useState<string | null>(null);

  const handleChange = (event: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => {
    const { name, type, value, checked } = event.target;
    setFormState((prev) => ({
      ...prev,
      [name]: name === "initial_rating" ? Number(value) : type === "checkbox" ? checked : value,
    }));
  };

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setSuccess(null);
    const ok = await register({
      ...formState,
    });
    if (ok) {
      setSuccess("Cuenta creada e inicio de sesión exitoso. Completa el cuestionario inicial para afinar tu rating.");
      setTimeout(() => {
        router.push("/questionnaire");
      }, 1500);
    }
  };

  return (
    <section className="mx-auto mt-8 w-full max-w-3xl space-y-6 rounded-3xl border border-slate-200 bg-white p-8 shadow-sm">
      <header className="space-y-1 text-center">
        <h2 className="text-2xl font-semibold text-slate-900">Crear cuenta</h2>
        <p className="text-sm text-slate-600">
          Sumate a la comunidad, completá tu perfil y recibí sugerencias personalizadas.
        </p>
      </header>
      <form className="grid grid-cols-1 gap-4 md:grid-cols-2" onSubmit={handleSubmit}>
        <div className="flex flex-col gap-1">
          <label htmlFor="first_name" className="text-sm font-medium text-slate-700">
            Nombre
          </label>
          <input
            id="first_name"
            name="first_name"
            value={formState.first_name}
            onChange={handleChange}
            className="rounded-xl border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
            required
          />
        </div>
        <div className="flex flex-col gap-1">
          <label htmlFor="last_name" className="text-sm font-medium text-slate-700">
            Apellido
          </label>
          <input
            id="last_name"
            name="last_name"
            value={formState.last_name}
            onChange={handleChange}
            className="rounded-xl border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
            required
          />
        </div>
        <div className="flex flex-col gap-1">
          <label htmlFor="email" className="text-sm font-medium text-slate-700">
            Email
          </label>
          <input
            id="email"
            name="email"
            type="email"
            value={formState.email}
            onChange={handleChange}
            className="rounded-xl border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
            required
          />
        </div>
        <div className="flex flex-col gap-1">
          <label htmlFor="password" className="text-sm font-medium text-slate-700">
            Contraseña
          </label>
          <input
            id="password"
            name="password"
            type="password"
            value={formState.password}
            onChange={handleChange}
            className="rounded-xl border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
            required
          />
        </div>
        <div className="flex flex-col gap-1">
          <label htmlFor="city" className="text-sm font-medium text-slate-700">
            Ciudad
          </label>
          <input
            id="city"
            name="city"
            value={formState.city}
            onChange={handleChange}
            className="rounded-xl border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
            required
          />
        </div>
        <div className="flex flex-col gap-1">
          <label htmlFor="playing_hand" className="text-sm font-medium text-slate-700">
            Mano hábil
          </label>
          <select
            id="playing_hand"
            name="playing_hand"
            value={formState.playing_hand}
            onChange={handleChange}
            className="rounded-xl border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
          >
            {HAND_OPTIONS.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </div>
        <div className="flex flex-col gap-1 md:col-span-2">
          <label htmlFor="preferred_surfaces" className="text-sm font-medium text-slate-700">
            Superficies preferidas (coma separadas)
          </label>
          <input
            id="preferred_surfaces"
            name="preferred_surfaces"
            value={formState.preferred_surfaces}
            onChange={handleChange}
            placeholder="clay,hard"
            className="rounded-xl border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
          />
        </div>
        <div className="flex flex-col gap-1 md:col-span-2">
          <label htmlFor="available_time_slots" className="text-sm font-medium text-slate-700">
            Disponibilidad horaria (tags separados por coma)
          </label>
          <input
            id="available_time_slots"
            name="available_time_slots"
            value={formState.available_time_slots}
            onChange={handleChange}
            placeholder="weekday_evenings,weekend_mornings"
            className="rounded-xl border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
          />
        </div>
        <div className="flex flex-col gap-1">
          <label htmlFor="initial_rating" className="text-sm font-medium text-slate-700">
            Rating inicial
          </label>
          <input
            id="initial_rating"
            name="initial_rating"
            type="number"
            min={200}
            max={3000}
            value={formState.initial_rating}
            onChange={handleChange}
            className="rounded-xl border border-slate-300 px-3 py-2 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
          />
        </div>
        <label className="md:col-span-2 flex items-center gap-3 rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-700">
          <input
            type="checkbox"
            name="notify_matchmaking"
            checked={formState.notify_matchmaking}
            onChange={handleChange}
            className="h-4 w-4 rounded border-slate-300 text-blue-600 focus:ring-blue-200"
          />
          Quiero recibir sugerencias de matchmaking
        </label>
        <div className="md:col-span-2">
          <button
            type="submit"
            className="w-full rounded-full bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-200"
            disabled={loading}
          >
            {loading ? "Creando cuenta…" : "Crear cuenta"}
          </button>
        </div>
        <div className="md:col-span-2 space-y-2">
          {error && <p className="text-sm text-red-600">{error}</p>}
          {success && <p className="text-sm text-green-600">{success}</p>}
        </div>
        <p className="md:col-span-2 text-center text-sm text-slate-600">
          ¿Ya tenés cuenta?{" "}
          <a className="font-semibold text-blue-600 underline-offset-4 hover:underline" href="/login">
            Iniciá sesión
          </a>
        </p>
      </form>
    </section>
  );
}
