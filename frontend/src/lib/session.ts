export type SessionUser = {
  name: string;
  email?: string;
};

function decodeTokenPayload() {
  const token = localStorage.getItem("shiftIQ_token");
  const encodedPayload = token?.split(".")[1];
  if (!encodedPayload) return null;

  try {
    const normalized = encodedPayload.replace(/-/g, "+").replace(/_/g, "/");
    const padded = normalized.padEnd(Math.ceil(normalized.length / 4) * 4, "=");
    return JSON.parse(atob(padded)) as Record<string, unknown>;
  } catch {
    return null;
  }
}

export function getSessionUser(): SessionUser {
  const payload = decodeTokenPayload();
  const email = typeof payload?.email === "string" ? payload.email : undefined;
  const name = [payload?.username, payload?.name, payload?.sub, email].find(
    (value): value is string => typeof value === "string" && value.trim().length > 0,
  );

  return { name: name ?? "Account", email };
}

export function getInitials(name: string) {
  return name
    .split(/[\s@._-]+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part.charAt(0))
    .join("")
    .toUpperCase() || "A";
}
