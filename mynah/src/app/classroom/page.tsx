export default function ClassroomPage() {
  return (
    <div style={{ padding: '2rem' }}>
      <h1 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: '0.5rem' }}>📝 Google Classroom</h1>
      <p style={{ color: 'var(--text-secondary)', marginBottom: '2rem' }}>
        View your Google Classroom courses, assignments, and announcements.
      </p>
      <div className="card animate-pulse-glow">
        <div style={{ textAlign: 'center', padding: '3rem 0' }}>
          <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>📝</div>
          <h2 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '0.5rem' }}>
            Google Classroom Integration
          </h2>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem', maxWidth: '400px', margin: '0 auto' }}>
            Connect your Google account to view courses, assignments, and announcements directly in Mynah.
          </p>
          <button className="btn btn-primary" style={{ marginTop: '1.5rem' }} disabled>
            🔗 Connect Google Account
          </button>
        </div>
      </div>
    </div>
  );
}
