'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';

const NAV_ITEMS = [
  { href: '/dashboard', label: 'Dashboard', icon: '🏠' },
  { href: '/chat', label: 'Mynah Chat', icon: '🐦' },
  { href: '/enroll', label: 'Enrollment', icon: '📋' },
  { href: '/curriculum', label: 'Curriculum', icon: '📚' },
  { href: '/grades', label: 'Grades', icon: '📊' },
  { href: '/payments', label: 'Payments', icon: '💳' },
  { href: '/classroom', label: 'Classroom', icon: '📝' },
  { href: '/canvas', label: 'Canvas', icon: '🎨' },
];

const ADMIN_ITEMS = [
  { href: '/admin', label: 'Admin Panel', icon: '⚙️' },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <nav className="sidebar">
      {/* Logo */}
      <div style={{ padding: '0 1.25rem', marginBottom: '2rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          <div
            style={{
              width: '2.5rem',
              height: '2.5rem',
              borderRadius: 'var(--radius-md)',
              background:
                'linear-gradient(135deg, var(--tubbataha-primary), var(--tubbataha-accent))',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: '1.25rem',
            }}
          >
            🐦
          </div>
          <div>
            <div
              style={{
                fontWeight: 700,
                fontSize: '1rem',
                color: 'var(--text-primary)',
              }}
            >
              Mynah
            </div>
            <div
              style={{
                fontSize: '0.7rem',
                color: 'var(--text-muted)',
                letterSpacing: '0.05em',
              }}
            >
              PROJECT TUBBATAHA
            </div>
          </div>
        </div>
      </div>

      {/* Main Navigation */}
      <div style={{ flex: 1 }}>
        <div
          style={{
            fontSize: '0.7rem',
            fontWeight: 600,
            color: 'var(--text-muted)',
            padding: '0 1.25rem',
            marginBottom: '0.5rem',
            letterSpacing: '0.08em',
          }}
        >
          MAIN
        </div>
        {NAV_ITEMS.map((item) => (
          <Link
            key={item.href}
            href={item.href}
            className={`sidebar-link ${pathname === item.href ? 'active' : ''}`}
          >
            <span>{item.icon}</span>
            <span>{item.label}</span>
          </Link>
        ))}

        <div
          style={{
            height: '1px',
            background: 'var(--border-subtle)',
            margin: '1rem 1.25rem',
          }}
        />

        <div
          style={{
            fontSize: '0.7rem',
            fontWeight: 600,
            color: 'var(--text-muted)',
            padding: '0 1.25rem',
            marginBottom: '0.5rem',
            letterSpacing: '0.08em',
          }}
        >
          SYSTEM
        </div>
        {ADMIN_ITEMS.map((item) => (
          <Link
            key={item.href}
            href={item.href}
            className={`sidebar-link ${pathname === item.href ? 'active' : ''}`}
          >
            <span>{item.icon}</span>
            <span>{item.label}</span>
          </Link>
        ))}
      </div>

      {/* Footer */}
      <div
        style={{
          padding: '1rem 1.25rem',
          borderTop: '1px solid var(--border-subtle)',
          fontSize: '0.75rem',
          color: 'var(--text-muted)',
        }}
      >
        <div>🐠 Tubbataha v0.1</div>
        <div style={{ marginTop: '0.25rem' }}>Palawan State University</div>
      </div>
    </nav>
  );
}
