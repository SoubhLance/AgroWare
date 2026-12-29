# AgroWare frontend

React, TypeScript, Vite, Tailwind and shadcn/ui. See the [main README](../README.md) for setup.

| Command | Purpose |
|---|---|
| `npm run dev` | Development server on port 8080; `/api` goes to `localhost:8000` |
| `npm run build` | Production build in `dist/` |
| `npm test` | Tests |
| `npm run lint` | ESLint |

## Structure

| Path | Contents |
|---|---|
| `src/lib/api.ts` | The one place that calls the backend |
| `src/services/`, `src/lib/crop-api.ts` | Diagnosis, chat and crop requests |
| `src/pages/` | One file per page |
| `src/components/ui/` | shadcn/ui components |
| `supabase/profile.sql` | Database setup for user profiles |

Settings come from `.env` in the repository root. To host the frontend apart from the backend (for example on Vercel), set the project root to `frontend`, set `VITE_API_BASE_URL` to the backend's address, and add the site to the backend's `CORS_ORIGINS`.
