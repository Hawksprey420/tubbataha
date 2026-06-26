export default function GradesPage() {
  return (
    <div style={{ padding: '2rem' }}>
      <h1 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: '0.5rem' }}>📊 Grades</h1>
      <p style={{ color: 'var(--text-secondary)', marginBottom: '2rem' }}>
        View your grades per term and overall GWA.
      </p>
      <div className="card">
        <h2 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '0.75rem' }}>Grade History</h2>
        <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>
          Your grades will appear here once connected to Tandikan and grade sheets are submitted.
        </p>
      </div>
    </div>
  );
}
