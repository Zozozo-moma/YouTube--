import "./globals.css";
export const metadata = { title: "ClipHunter — лучшие моменты из видео", description: "AI находит интересные моменты в видео и готовит короткие клипы." };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="ru"><body>{children}</body></html>;
}
