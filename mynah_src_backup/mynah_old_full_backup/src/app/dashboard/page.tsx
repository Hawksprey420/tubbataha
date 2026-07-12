export default function DashboardPage() {
  return (
    <div style={{ padding: '2rem' }}>
      {/* Header */}
      <div className="animate-fade-in" style={{ marginBottom: '2rem' }}>
        <h1 style={{ fontSize: '1.75rem', fontWeight: 700, marginBottom: '0.5rem' }}>
          Good day, <span style={{ color: 'var(--tubbataha-primary)' }}>Student</span> 👋
        </h1>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
          Welcome to Project Tubbataha — your intelligent student portal.
        </p>
      </div>

      {/* Stat Cards */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
          gap: '1rem',
          marginBottom: '2rem',
        }}
      >
        <StatCard icon="📚" label="Enrolled Subjects" value="—" color="var(--tubbataha-primary)" />
        <StatCard icon="📊" label="Current GWA" value="—" color="var(--success)" />
        <StatCard icon="💳" label="Balance" value="₱—" color="var(--warning)" />
        <StatCard icon="📋" label="Curriculum Progress" value="—%" color="var(--info)" />
      </div>

      {/* Quick Actions */}
      <div className="card" style={{ marginBottom: '2rem' }}>
        <h2 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '1rem' }}>
          ⚡ Quick Actions
        </h2>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.75rem' }}>
          <QuickAction href="/chat" icon="🐦" label="Ask Mynah" />
          <QuickAction href="/enroll" icon="📋" label="Enroll" />
          <QuickAction href="/grades" icon="📊" label="View Grades" />
          <QuickAction href="/payments" icon="💳" label="Pay Tuition" />
          <QuickAction href="/curriculum" icon="📚" label="Curriculum" />
          <QuickAction href="/classroom" icon="📝" label="Classroom" />
        </div>
      </div>

      {/* System Status */}
      <div className="card">
        <h2 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '1rem' }}>
          🐠 System Status
        </h2>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
          <StatusRow icon="🦅" name="Tandikan (SIS)" status="Online" variant="success" />
          <StatusRow icon="🦝" name="Bintanong (AI)" status="Phase 3" variant="warning" />
          <StatusRow icon="🐦" name="Mynah (Orchestrator)" status="Active" variant="success" />
          <StatusRow icon="📝" name="Google Classroom" status="Not Connected" variant="warning" />
          <StatusRow icon="🎨" name="Canvas LMS" status="Not Connected" variant="warning" />
          <StatusRow icon="💳" name="PayMongo / PayPal" status="Not Connected" variant="warning" />
        </div>
      </div>
    </div>
  );
}

function StatCard({
  icon,
  label,
  value,
  color,
}: {
  icon: string;
  label: string;
  value: string;
  color: string;
}) {
  return (
    <div className="card-stat animate-fade-in">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start' }}>
        <div>
          <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '0.25rem' }}>
            {label}
          </div>
          <div style={{ fontSize: '1.5rem', fontWeight: 700, color }}>{value}</div>
        </div>
        <div style={{ fontSize: '1.5rem' }}>{icon}</div>
      </div>
    </div>
  );
}

function QuickAction({ href, icon, label }: { href: string; icon: string; label: string }) {
  return (
    <a
      href={href}
      className="btn btn-ghost"
      style={{ textDecoration: 'none' }}
    >
      <span>{icon}</span>
      <span>{label}</span>
    </a>
  );
}

function StatusRow({
  icon,
  name,
  status,
  variant,
}: {
  icon: string;
  name: string;
  status: string;
  variant: 'success' | 'warning' | 'danger';
}) {
  return (
    <div
      style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        padding: '0.5rem 0',
        borderBottom: '1px solid var(--border-subtle)',
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        <span>{icon}</span>
        <span style={{ fontSize: '0.875rem' }}>{name}</span>
      </div>
      <span className={`badge badge-${variant}`}>{status}</span>
    </div>
  );
}
