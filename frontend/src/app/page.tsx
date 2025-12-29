export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-24">
      <div className="z-10 max-w-5xl w-full items-center justify-center font-mono text-sm">
        <h1 className="text-4xl font-bold mb-4">Mangaka.dev</h1>
        <p className="text-xl mb-8">Anime-Style Storyboard Generator</p>
        <a
          href="/projects/new"
          className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
        >
          Create New Project
        </a>
      </div>
    </main>
  )
}

