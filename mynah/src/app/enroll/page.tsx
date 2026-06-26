export default function EnrollPage() {
  return (
    <div style={{ padding: '2rem' }}>
      <h1 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: '0.5rem' }}>
        📋 Enrollment
      </h1>
      <p style={{ color: 'var(--text-secondary)', marginBottom: '2rem' }}>
        Enroll for the current term, view your load, or request add/drop/change.
      </p>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '1rem' }}>
        <div className="card">
          <h2 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '0.75rem' }}>
            Enrollment Status
          </h2>
          <div className="badge badge-warning" style={{ marginBottom: '1rem' }}>Not Enrolled</div>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem', marginBottom: '1rem' }}>
            Connect to the Tandikan API to check your enrollment eligibility and enroll in subjects.
          </p>
          <a href="/chat" className="btn btn-primary" style={{ textDecoration: 'none' }}>
            🐦 Ask Mynah "Can I enroll?"
          </a>
        </div>

        <div className="card">
          <h2 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '0.75rem' }}>
            Current Load
          </h2>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>
            No subjects enrolled for this term.
          </p>
        </div>

        <div className="card">
          <h2 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '0.75rem' }}>
            Add/Drop/Change
          </h2>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem', marginBottom: '1rem' }}>
            Request to add, drop, or change subjects during the designated period.
          </p>
          <button className="btn btn-ghost" disabled>
            Not Available
          </button>
        </div>
      </div>
    </div>
  );
}
