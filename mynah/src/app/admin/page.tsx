export default function AdminPage() {
  return (
    <div style={{ padding: '2rem' }}>
      <h1 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: '0.5rem' }}>⚙️ Admin Panel</h1>
      <p style={{ color: 'var(--text-secondary)', marginBottom: '2rem' }}>
        System administration and configuration.
      </p>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1rem' }}>
        <a href="http://localhost:8000/admin/" target="_blank" rel="noopener noreferrer" style={{ textDecoration: 'none' }}>
          <div className="card" style={{ cursor: 'pointer' }}>
            <div style={{ fontSize: '2rem', marginBottom: '0.75rem' }}>🦅</div>
            <h2 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '0.5rem' }}>
              Tandikan Admin
            </h2>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>
              Django admin for managing SIS data (students, subjects, sections, enrollment)
            </p>
          </div>
        </a>

        <a href="http://localhost:8000/api/docs/" target="_blank" rel="noopener noreferrer" style={{ textDecoration: 'none' }}>
          <div className="card" style={{ cursor: 'pointer' }}>
            <div style={{ fontSize: '2rem', marginBottom: '0.75rem' }}>📖</div>
            <h2 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '0.5rem' }}>
              API Documentation
            </h2>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>
              Swagger UI — browse and test all Tandikan REST API endpoints
            </p>
          </div>
        </a>

        <div className="card">
          <div style={{ fontSize: '2rem', marginBottom: '0.75rem' }}>🐦</div>
          <h2 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '0.5rem' }}>
            Mynah Config
          </h2>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>
            Tool registry, intent classifier stats, and orchestration configuration
          </p>
          <span className="badge badge-warning" style={{ marginTop: '0.5rem' }}>Coming Soon</span>
        </div>
      </div>
    </div>
  );
}
