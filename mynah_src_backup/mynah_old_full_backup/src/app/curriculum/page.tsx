export default function CurriculumPage() {
  return (
    <div style={{ padding: '2rem' }}>
      <h1 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: '0.5rem' }}>
        📚 Curriculum Progress
      </h1>
      <p style={{ color: 'var(--text-secondary)', marginBottom: '2rem' }}>
        Track your academic progress through your program curriculum.
      </p>

      <div className="card" style={{ marginBottom: '1.5rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
          <h2 style={{ fontSize: '1.1rem', fontWeight: 600 }}>Overall Progress</h2>
          <span className="badge badge-info">Connect Tandikan</span>
        </div>
        <div style={{ background: 'var(--bg-elevated)', borderRadius: 'var(--radius-lg)', height: '0.5rem', overflow: 'hidden' }}>
          <div style={{ width: '0%', height: '100%', background: 'linear-gradient(90deg, var(--tubbataha-primary), var(--tubbataha-accent))', borderRadius: 'var(--radius-lg)', transition: 'width 1s ease' }} />
        </div>
        <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem', marginTop: '0.5rem' }}>
          0 of 0 subjects completed • 0 units earned
        </p>
      </div>

      <div className="card">
        <h2 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '0.75rem' }}>
          Course Outline
        </h2>
        <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>
          Your curriculum and course outline will appear here once connected to Tandikan.
        </p>
        <a href="/chat" className="btn btn-ghost" style={{ marginTop: '1rem', textDecoration: 'none' }}>
          🐦 Ask Mynah about curriculum progress
        </a>
      </div>
    </div>
  );
}
