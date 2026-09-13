import { useState } from "react";
import type { FormEvent } from "react";
import { Activity } from "lucide-react";
import { Link, useNavigate } from "react-router-dom";
import { authService } from "@/services/authService";

export default function Register() {
  const navigate = useNavigate();

  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    setError("");
    setLoading(true);

    try {
      await authService.register({
        username,
        email,
        password,
      });

      navigate("/login");
    } catch (err: any) {
      const message =
        err?.response?.data?.detail ||
        "Registration failed. Please try again.";

      setError(message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="relative flex min-h-screen items-center justify-center overflow-hidden bg-background px-4 py-8">
      <div className="absolute inset-x-0 top-0 h-72 bg-gradient-to-br from-slate-950 via-slate-800 to-cyan-700" />
      <div className="absolute -left-24 top-12 size-80 rounded-full bg-white/10 blur-3xl" />
      <div className="absolute -right-20 top-36 size-72 rounded-full bg-cyan-200/15 blur-3xl" />

      <div className="relative w-full max-w-md rounded-3xl border border-border bg-[var(--card)] p-8 shadow-2xl shadow-slate-950/15 sm:p-10">
        <div className="mb-8">
          <div className="mb-7 flex items-center gap-3">
            <div className="flex size-11 items-center justify-center rounded-xl bg-slate-900 text-white shadow-lg shadow-slate-950/15 dark:bg-cyan-700">
              <Activity className="size-6" />
            </div>
            <span className="text-xl font-semibold tracking-tight text-foreground">ShiftIQ</span>
          </div>

          <p className="mb-2 text-sm font-medium text-cyan-700 dark:text-cyan-400">
            SHIFTIQ WORKSPACE
          </p>

          <h1 className="text-3xl font-semibold tracking-tight text-foreground">
            Create account
          </h1>

          <p className="mt-3 text-sm text-muted-foreground">
            Start monitoring your ML systems with ShiftIQ
          </p>
        </div>

        {error && (
          <div className="mb-5 rounded-lg bg-red-50 px-4 py-3 text-sm text-red-600">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-5">
          <div>
            <label className="mb-2 block text-sm font-medium text-foreground">
              Username
            </label>

            <input
              type="text"
              value={username}
              onChange={(event) => setUsername(event.target.value)}
              placeholder="Your username"
              required
              className="w-full rounded-xl border border-input bg-[var(--card)] px-4 py-3 text-foreground outline-none transition placeholder:text-muted-foreground focus:border-cyan-700 focus:ring-2 focus:ring-cyan-700/20"
            />
          </div>

          <div>
            <label className="mb-2 block text-sm font-medium text-foreground">
              Email
            </label>

            <input
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="you@example.com"
              required
              className="w-full rounded-xl border border-input bg-[var(--card)] px-4 py-3 text-foreground outline-none transition placeholder:text-muted-foreground focus:border-cyan-700 focus:ring-2 focus:ring-cyan-700/20"
            />
          </div>

          <div>
            <label className="mb-2 block text-sm font-medium text-foreground">
              Password
            </label>

            <input
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              placeholder="Create a password"
              required
              className="w-full rounded-xl border border-input bg-[var(--card)] px-4 py-3 text-foreground outline-none transition placeholder:text-muted-foreground focus:border-cyan-700 focus:ring-2 focus:ring-cyan-700/20"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-xl bg-cyan-700 px-4 py-3 font-medium text-white shadow-lg shadow-cyan-950/15 transition hover:bg-cyan-800 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {loading ? "Creating account..." : "Create Account"}
          </button>
        </form>

        <p className="mt-6 text-center text-sm text-muted-foreground">
          Already have an account?{" "}
          <Link
            to="/login"
            className="font-medium text-cyan-700 hover:text-cyan-800 dark:text-cyan-400 dark:hover:text-cyan-300"
          >
            Sign in
          </Link>
        </p>
      </div>
    </div>
  );
}
