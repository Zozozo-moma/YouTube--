"use client";
import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { createJob } from "@/lib/api";
export default function VideoForm() {
  const [url, setUrl] = useState(""); const [rights, setRights] = useState(false);
  const [loading, setLoading] = useState(false); const [error, setError] = useState("");
  const router = useRouter();
  async function submit(e: FormEvent) {
    e.preventDefault(); setError("");
    if (!rights) { setError("Подтвердите, что у вас есть право обрабатывать это видео."); return; }
    setLoading(true);
    try { const job = await createJob(url, rights); router.push(`/jobs/${job.jobId}`); }
    catch (e) { setError(e instanceof Error ? e.message : "Ошибка создания задачи"); }
    finally { setLoading(false); }
  }
  return <form onSubmit={submit} className="w-full max-w-2xl">
    <div className="flex flex-col sm:flex-row gap-2 rounded-2xl border border-white/10 bg-white/[.06] p-2 shadow-2xl shadow-blue-950/30">
      <input value={url} onChange={e => setUrl(e.target.value)} type="url" required placeholder="Вставьте ссылку на YouTube-видео" className="min-w-0 flex-1 bg-transparent px-4 py-4 text-white outline-none placeholder:text-white/35" />
      <button disabled={loading || !url.trim()} className="rounded-xl bg-blue-600 px-6 py-4 font-semibold transition hover:bg-blue-500 disabled:opacity-50">{loading ? "Создаём задачу…" : "Найти лучшие моменты"}</button>
    </div>
    <label className="mt-4 flex items-start gap-3 text-left text-xs leading-5 text-white/50"><input type="checkbox" checked={rights} onChange={e => setRights(e.target.checked)} className="mt-1 accent-blue-500" />Я подтверждаю, что имею законные основания для обработки этого видео и соблюдаю правила YouTube.</label>
    {error && <p role="alert" className="mt-3 text-sm text-red-400">{error}</p>}
  </form>;
}
