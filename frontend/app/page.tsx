import HealthStatus from "./health-status";

export default function Home() {
  return (
    <div className="min-h-screen bg-zinc-50 font-sans text-zinc-950 dark:bg-zinc-950 dark:text-zinc-50">
      <main className="mx-auto w-full max-w-6xl px-6 py-10">
        <header className="flex flex-col gap-4 border-b border-zinc-300 pb-5 dark:border-zinc-700 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h1 className="text-2xl font-semibold text-zinc-950 dark:text-zinc-50">
              Fantasy Traders
            </h1>
            <p className="text-sm text-zinc-600 dark:text-zinc-400">
              Sports market research and simulated trading.
            </p>
          </div>
          <HealthStatus />
        </header>
        <section className="mt-10" aria-labelledby="overview-title">
          <h2
            id="overview-title"
            className="text-sm font-semibold uppercase tracking-wide text-zinc-500"
          >
            Overview
          </h2>
          <div className="mt-4 border-t border-zinc-300 py-6 dark:border-zinc-700">
            <p className="font-medium">No market data connected</p>
            <p className="mt-1 text-sm text-zinc-600 dark:text-zinc-400">
              Sports research will appear here once a data source is configured.
            </p>
          </div>
        </section>
      </main>
    </div>
  );
}
