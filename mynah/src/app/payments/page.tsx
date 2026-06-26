export default function PaymentsPage() {
  return (
    <div style={{ padding: '2rem' }}>
      <h1 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: '0.5rem' }}>💳 Payments</h1>
      <p style={{ color: 'var(--text-secondary)', marginBottom: '2rem' }}>
        View your assessment and make payments via PayMongo QRPH or PayPal.
      </p>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1rem' }}>
        <div className="card">
          <h2 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '0.75rem' }}>Assessment</h2>
          <div style={{ fontSize: '2rem', fontWeight: 700, color: 'var(--tubbataha-primary)', marginBottom: '0.5rem' }}>₱—</div>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>Total assessment for current term</p>
        </div>

        <div className="card">
          <h2 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '0.75rem' }}>Pay Online</h2>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            <button className="btn btn-ghost" disabled>
              📱 PayMongo QRPH — Coming Soon
            </button>
            <button className="btn btn-ghost" disabled>
              🅿️ PayPal Sandbox — Coming Soon
            </button>
          </div>
        </div>

        <div className="card">
          <h2 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '0.75rem' }}>Payment History</h2>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>No payments recorded yet.</p>
        </div>
      </div>
    </div>
  );
}
