import VideoForm from "@/components/video-form";
export default function Home() {
  return <main className="min-h-screen">
    <header className="mx-auto flex max-w-6xl items-center justify-between px-6 py-6"><a href="/" className="text-xl font-black tracking-tight"><span className="text-blue-400">Clip</span>Hunter</a><a href="/how-it-works" className="text-sm text-white/55 hover:text-white">Как это работает</a></header>
    <section className="mx-auto flex max-w-5xl flex-col items-center px-6 pb-24 pt-20 text-center sm:pt-28">
      <span className="mb-7 rounded-full border border-blue-400/20 bg-blue-400/10 px-4 py-2 text-xs font-semibold tracking-wide text-blue-300">AI HIGHLIGHT FINDER</span>
      <h1 className="text-4xl font-black leading-tight sm:text-6xl">Найдите лучшие моменты <span className="block text-blue-400">в YouTube-видео</span></h1>
      <p className="mt-6 max-w-2xl text-base leading-7 text-white/55 sm:text-lg">Вставьте ссылку — получите до 3 самостоятельных клипов по 60–90 секунд.</p>
      <div className="mt-10 flex w-full justify-center"><VideoForm /></div>
      <div className="mt-16 grid w-full gap-4 text-left sm:grid-cols-3">{[["01","Вставьте ссылку","Укажите публичное видео, которое имеете право обрабатывать."],["02","AI найдёт моменты","Анализируем смысл, хук и завершённость фрагментов."],["03","Скачайте клипы","Смотрите результат и скачивайте готовые MP4."]].map(([n,t,d])=><div key={n} className="rounded-2xl border border-white/10 bg-white/[.035] p-6"><span className="text-sm font-bold text-blue-400">{n}</span><h2 className="mt-4 font-bold">{t}</h2><p className="mt-2 text-sm leading-6 text-white/45">{d}</p></div>)}</div>
    </section>
    <footer className="border-t border-white/10 px-6 py-8 text-center text-xs leading-6 text-white/35">Сервис предназначен для анализа публичных видео и создания коротких фрагментов. Пользователь несёт ответственность за соблюдение авторских прав, правил YouTube и применимого законодательства. Не используйте сервис для скачивания и распространения контента без разрешения правообладателя.</footer>
  </main>;
}
