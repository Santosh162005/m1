export default function App() {
  return (
    <main className="min-h-screen bg-slate-950 text-slate-100">
      <section className="mx-auto flex max-w-5xl flex-col gap-10 px-6 py-16 md:py-24">
        <header className="space-y-4">
          <p className="text-sm uppercase tracking-[0.2em] text-slate-400">Project Generated</p>
          <h1 className="text-4xl font-semibold tracking-tight md:text-5xl">
            Professional Movie Ticket Booking System
          </h1>
          <p className="max-w-3xl text-slate-300">
            The requested Flask + MySQL project has been scaffolded in this workspace with templates, static assets,
            SQL schema, authentication, booking flow, and dashboard pages.
          </p>
        </header>

        <section className="grid gap-4 text-sm text-slate-300 md:grid-cols-2">
          <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-5">
            <h2 className="mb-2 font-medium text-white">Backend</h2>
            <p>File: app.py</p>
            <p>Stack: Flask + mysql-connector-python</p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-5">
            <h2 className="mb-2 font-medium text-white">Database</h2>
            <p>File: database.sql</p>
            <p>Includes users, movies, bookings, seats tables + seed data</p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-5">
            <h2 className="mb-2 font-medium text-white">Templates</h2>
            <p>Path: templates/</p>
            <p>Home, auth, movies, booking, confirmation, dashboard</p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-5">
            <h2 className="mb-2 font-medium text-white">Static Assets</h2>
            <p>Path: static/css/style.css and static/js/main.js</p>
            <p>Responsive styles, seat grid UI, loading buttons</p>
          </div>
        </section>

        <p className="text-sm text-slate-400">
          Open the project files to run the Flask app using the setup guide shared in the response.
        </p>
      </section>
    </main>
  );
}
