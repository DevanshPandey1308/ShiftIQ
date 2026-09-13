import { useState } from "react";
import type { FormEvent } from "react";
import { Activity, ArrowRight, LockKeyhole } from "lucide-react";
import { Link, useNavigate } from "react-router-dom";
import { authService } from "@/services/authService";

export default function Login() {
  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    setError("");
    setLoading(true);

    try {
      await authService.login(email, password);
      navigate("/");
    } catch (err: any) {
      const message =
        err?.response?.data?.detail ||
        "Login failed. Please check your credentials.";

      setError(message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="relative flex min-h-screen items-center justify-center overflow-hidden bg-background px-4 py-8">
      <div className="absolute inset-x-0 top-0 h-80 bg-gradient-to-br from-slate-950 via-slate-800 to-cyan-700" />

      <div className="absolute -left-24 top-12 size-80 rounded-full bg-white/15 blur-3xl" />

      <div className="absolute -right-20 top-36 size-72 rounded-full bg-cyan-200/15 blur-3xl" />

      <div className="relative grid w-full max-w-5xl overflow-hidden rounded-3xl border border-border bg-card shadow-2xl shadow-slate-950/20 lg:grid-cols-[1.05fr_.95fr]">
        <section className="hidden min-h-[620px] flex-col justify-between bg-gradient-to-br from-slate-950 via-slate-800 to-cyan-700 p-10 text-white lg:flex">
          <div className="flex items-center gap-3">
            <div className="flex size-11 items-center justify-center rounded-xl bg-white/15 ring-1 ring-white/25">
              <Activity className="size-6" />
            </div>

            <span className="text-xl font-semibold tracking-tight">
              ShiftIQ
            </span>
          </div>

          <div>
            <p className="text-sm font-medium uppercase tracking-[0.2em] text-slate-200">
              Drift intelligence
            </p>

            <h2 className="mt-4 max-w-sm text-4xl font-semibold leading-tight">
              See data shifts before they affect your models.
            </h2>

            <p className="mt-5 max-w-md text-base leading-7 text-slate-200">
              Monitor dataset health, investigate drift, and keep your ML
              systems dependable from one focused workspace.
            </p>
          </div>

          <div className="flex items-center gap-3 text-sm text-slate-200">
            <LockKeyhole className="size-4" />
            Secure workspace access
          </div>
        </section>

        <div className="relative z-10 w-full bg-[var(--card)] p-7 sm:p-10">
          <div className="mb-10 lg:hidden">
            <div className="mb-6 flex size-11 items-center justify-center rounded-xl bg-primary text-primary-foreground shadow-lg shadow-primary/25">
              <Activity className="size-6" />
            </div>
          </div>

          <div className="mb-8">
            <p className="mb-2 text-sm font-medium text-cyan-700 dark:text-cyan-400">
              SHIFTIQ WORKSPACE
            </p>

            <h1 className="text-3xl font-semibold tracking-tight text-foreground">
              Welcome back
            </h1>

            <p className="mt-4 text-sm text-muted-foreground">
              Sign in to continue monitoring your ML systems.
            </p>
          </div>

          {error && (
            <div className="mb-5 rounded-lg bg-red-50 px-4 py-3 text-sm text-red-600">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-5">
            <div>
              <label
                htmlFor="email"
                className="mb-2 block text-sm font-medium text-foreground"
              >
                Email
              </label>

              <input
                id="email"
                type="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                placeholder="you@example.com"
                autoComplete="email"
                required
                className="w-full rounded-xl border border-input bg-card px-4 py-3 text-foreground outline-none transition placeholder:text-muted-foreground focus:border-cyan-700 focus:ring-2 focus:ring-cyan-700/20"
              />
            </div>

            <div>
              <label
                htmlFor="password"
                className="mb-2 block text-sm font-medium text-foreground"
              >
                Password
              </label>

              <input
                id="password"
                type="password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                placeholder="Enter your password"
                autoComplete="current-password"
                required
                className="w-full rounded-xl border border-input bg-card px-4 py-3 text-foreground outline-none transition placeholder:text-muted-foreground focus:border-cyan-700 focus:ring-2 focus:ring-cyan-700/20"
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-cyan-700 px-4 py-3 font-medium text-white shadow-lg shadow-cyan-950/15 transition hover:bg-cyan-800 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {loading ? (
                "Signing in..."
              ) : (
                <>
                  Sign in
                  <ArrowRight className="size-4" />
                </>
              )}
            </button>
          </form>

          <p className="mt-6 text-center text-sm text-muted-foreground">
            Don't have an account?{" "}
            <Link
              to="/register"
              className="font-medium text-cyan-700 hover:text-cyan-800 dark:text-cyan-400 dark:hover:text-cyan-300"
            >
              Create one
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
