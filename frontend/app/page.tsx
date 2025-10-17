"use client";

import { useEffect } from "react";

export default function HomePage() {
  useEffect(() => {
    window.location.replace("/explore");
  }, []);

  return (
    <section>
      <p>Redirigiendo a la sección de exploración…</p>
    </section>
  );
}
