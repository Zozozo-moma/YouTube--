const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
export async function createJob(url: string, rightsConfirmed: boolean) {
  const res = await fetch(`${API}/api/jobs`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ url, rights_confirmed: rightsConfirmed }) });
  const body = await res.json();
  if (!res.ok) throw new Error(body.detail?.message || body.detail || "Не удалось создать задачу");
  return body as { jobId: string; status: string };
}
export async function getJob(id: string) {
  const res = await fetch(`${API}/api/jobs/${encodeURIComponent(id)}`, { cache: "no-store" });
  if (!res.ok) throw new Error("Не удалось получить статус задачи");
  return res.json();
}
