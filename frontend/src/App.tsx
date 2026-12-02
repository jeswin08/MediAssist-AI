import { Route, Routes } from 'react-router-dom'
import { useHealth } from './hooks/useHealth'

function HealthPage() {
  const { data, error, isError, isPending } = useHealth()

  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-950 px-6 text-slate-100">
      <section className="w-full max-w-md rounded-2xl border border-slate-800 bg-slate-900 p-8 text-center shadow-xl">
        <h1 className="text-3xl font-semibold tracking-tight">MediAssist AI</h1>
        <p className="mt-2 text-sm text-slate-400">Local development status</p>
        <p className="mt-8 text-lg font-medium" aria-live="polite">
          {isPending && 'Loading'}
          {isError && `Error: ${error.message}`}
          {!isPending && !isError && data?.status === 'ok' && 'Connected'}
        </p>
      </section>
    </main>
  )
}

function App() {
  return (
    <Routes>
      <Route path="/" element={<HealthPage />} />
    </Routes>
  )
}

export default App
