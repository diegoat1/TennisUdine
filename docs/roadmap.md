# Roadmap Tennis Udine

## Objetivo general

Construir una plataforma end-to-end para gestionar desafios de tenis en Udine: backend FastAPI con Postgres, calculo de rating (ELO o Glicko-2), matchmaking por ciudad y canchas comunitarias, mas un frontend Next.js. El objetivo final es ejecutar sin fallos los tests end-to-end del frontend.

---

## Estado actual

- [x] **Backend**: FastAPI con JWT, rutas de usuarios, autenticacion, partidos, ranking, matchmaking y cuestionario (`app/main.py`, `app/api/*`).
- [x] **Modelado de datos**: Tablas `users`, `profiles`, `ratings`, `courts`, `matches`, `match_participants`, `rating_history` en SQLAlchemy (`app/models.py`).
- [x] **Rating**: ELO adaptable y Glicko-2 implementados con historial (`app/services/rating.py`).
- [x] **Documentacion base**: README con instalacion, variables de entorno, testing y despliegue (`README.md`).

---

## Pasos siguientes

1. **Persistencia real**
   - [x] Alembic configurado (`alembic.ini`, `alembic/env.py`, `alembic/versions`).
   - [x] Dockerfile + `render.yaml` listos para despliegue containerizado.
   - [ ] Configurar Postgres administrado (Neon/Supabase) y definir `DATABASE_URL` en `.env`.
   - [ ] Ejecutar la migracion inicial en el entorno elegido.

2. **Instrumentacion y monitoreo**
   - [x] Logs estructurados con `structlog` (`app/logging.py`, middleware en `app/main.py`).
   - [x] Metricas Prometheus con `prometheus-fastapi-instrumentator` (`/metrics`).
   - [ ] Configurar alertas minimas (Render/Heroku o similar).

3. **Autenticacion avanzada**
   - [x] Refresh token y logout (`app/api/auth.py`).
   - [x] Politicas de contrasenas y rate limiting basico (`app/api/auth.py`, `app/rate_limiter.py`).
   - [ ] Soporte opcional para login con proveedores externos (Supabase Auth / Auth0).

4. **Motor de rating**
   - [x] Glicko-2 con desviacion y volatilidad (`app/services/rating.py`).
   - [x] CLI para recalcular ratings (`python -m app.cli recalc-ratings`).

5. **Matchmaking mejorado**
   - [x] Filtros por superficie, disponibilidad y exclusion de oponentes recientes (`/api/matchmaking/candidates`).
   - [x] Scoring avanzado (rating diff, superficie, disponibilidad, recencia) + stub de notificaciones.
   - [ ] Incorporar ubicacion de cancha y notificaciones reales (email/push).

6. **Frontend (Next.js)**
   - [x] Scaffold inicial con paginas Login, Registro, Explorar, Partido y Ranking (`frontend/app/*`).
   - [x] Integrar cliente API con React Query y formularios de onboarding basico.
   - [x] Flujo de creación de partido desde matchmaking (`/match/create`).
   - [x] Diseñar UI responsiva con Tailwind y componentes reutilizables.
   - [x] Completar flujo: registro -> cuestionario -> match -> confirmación -> ranking.

7. **QA y CI/CD**
   - [x] Tests backend iniciales con pytest + TestClient (`tests/`).
   - [x] Tests frontend iniciados con Playwright (`frontend/tests`).
   - [ ] Pipeline CI con lint + tests por commit.
   - [ ] Deploy automatico Render (backend) y Vercel/Netlify (frontend).

---

## Punto final deseado

8. **Validacion final**
   - [ ] Correr el frontend en modo produccion (`npm run build && npm run start`).
   - [ ] Ejecutar la suite end-to-end (`npm run test:e2e`).
   - [ ] Verificar que todas las pruebas pasen sin inconvenientes.

Cuando los pasos del 1 al 7 esten completados y el paso 8 se ejecute exitosamente, la plataforma estara lista para lanzamiento en produccion.
