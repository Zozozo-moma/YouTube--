type Clip = { id: string; start: number; end: number; duration: number; title: string; description: string; score: number; previewUrl?: string; downloadUrl?: string; videoId?: string };
const time = (n: number) => `${Math.floor(n / 60)}:${String(Math.floor(n % 60)).padStart(2, "0")}`;
export default function ClipCard({ clip }: { clip: Clip }) {
  const original = clip.videoId ? `https://www.youtube.com/watch?v=${clip.videoId}&t=${Math.floor(clip.start)}s` : undefined;
  return <article className="overflow-hidden rounded-2xl border border-white/10 bg-white/[.045]">
    {clip.previewUrl ? <video src={clip.previewUrl} controls playsInline preload="metadata" className="aspect-video w-full bg-black" /> : <div className="grid aspect-video place-items-center bg-white/5 text-sm text-white/40">Видео появится после обработки</div>}
    <div className="p-5"><div className="mb-3 flex justify-between text-xs text-blue-300"><span>{time(clip.start)} — {time(clip.end)} · {Math.round(clip.duration)} сек.</span><b>{clip.score}/100</b></div>
      <h3 className="mb-2 text-lg font-bold">{clip.title}</h3><p className="mb-5 text-sm leading-6 text-white/55">{clip.description}</p>
      <div className="flex flex-wrap gap-2">{clip.downloadUrl && <a className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold hover:bg-blue-500" href={clip.downloadUrl}>Скачать</a>}{original && <a className="rounded-lg border border-white/15 px-4 py-2 text-sm hover:bg-white/5" href={original} target="_blank" rel="noreferrer">Открыть на YouTube</a>}</div>
    </div>
  </article>;
}
