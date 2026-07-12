/**
 * Mynah — Response Composer
 * Transforms raw JSON tool responses into human-readable,
 * context-aware messages for the chat interface.
 */

import type { ToolResult, ComposedResponse } from './types';

/**
 * Compose a human-readable response from a tool result.
 */
export function compose(toolResult: ToolResult): ComposedResponse {
  if (!toolResult.success) {
    return composeError(toolResult);
  }

  const composer = COMPOSERS[toolResult.tool];
  if (composer) {
    return composer(toolResult);
  }

  return {
    message: JSON.stringify(toolResult.data, null, 2),
    data: toolResult.data,
    source: toolResult.tool,
    timestamp: new Date().toISOString(),
  };
}

// ─── Per-Tool Composers ─────────────────────────────────────────────────────

const COMPOSERS: Record<string, (result: ToolResult) => ComposedResponse> = {
  tandikan: composeTandikanResponse,
  bintanong: composeBintanongResponse,
  'google-classroom': composeGoogleClassroomResponse,
  canvas: composeCanvasResponse,
  'google-workspace': composeGoogleWorkspaceResponse,
  payments: composePaymentResponse,
};

function composeTandikanResponse(result: ToolResult): ComposedResponse {
  const data = result.data as Record<string, unknown>;

  switch (result.action) {
    case 'getEnrollmentPeriod': {
      const d = data as {
        academic_year?: string;
        term?: string;
        current_state?: string;
        start_date?: string;
        end_date?: string;
      };
      const stateLabels: Record<string, string> = {
        ENROLLMENT_OPEN: '✅ Enrollment is currently open',
        ENROLLMENT_OPEN_LATE: '⚠️ Enrollment is open (late enrollment fee applies)',
        ADD_CHANGE_OPEN: '📝 Add/Change period is currently open',
        DROP_OPEN: '❌ Drop period is currently open',
        GRADE_ENCODING_OPEN: '📊 Grade encoding period is currently open',
        CLOSED: '🔒 The academic term is currently closed',
        INACTIVE: '⏳ No active enrollment period',
      };
      const stateMsg =
        stateLabels[d.current_state || ''] || `Current state: ${d.current_state}`;
      return {
        message: `${stateMsg} for **${d.academic_year} ${d.term}**.\n\n${d.start_date ? `📅 Enrollment window: ${d.start_date} to ${d.end_date}` : ''}`,
        data,
        suggestions: ['Can I enroll?', "What's my balance?"],
        source: 'tandikan',
        timestamp: new Date().toISOString(),
      };
    }

    case 'getEnrollmentEligibility': {
      const d = data as {
        student_name?: string;
        is_eligible?: boolean;
        blocking_reasons?: string[];
        warnings?: string[];
      };
      if (d.is_eligible) {
        const warningText =
          d.warnings && d.warnings.length
            ? `\n\n⚠️ **Warnings:**\n${d.warnings.map((w) => `- ${w}`).join('\n')}`
            : '';
        return {
          message: `✅ **${d.student_name}**, you are eligible to enroll!${warningText}`,
          data,
          suggestions: ['Enroll now', "What's my curriculum progress?"],
          source: 'tandikan',
          timestamp: new Date().toISOString(),
        };
      } else {
        return {
          message: `❌ **${d.student_name}**, you are not eligible to enroll.\n\n**Blocking reasons:**\n${(d.blocking_reasons || []).map((r) => `- ${r}`).join('\n')}`,
          data,
          suggestions: ["What's my balance?", 'Contact registrar'],
          source: 'tandikan',
          timestamp: new Date().toISOString(),
        };
      }
    }

    case 'getStudentLoad': {
      const d = data as { student_load?: Array<{ subject_code: string; subject_title: string; schedule: string }> };
      const load = d.student_load || [];
      if (load.length === 0) {
        return {
          message: "📚 You don't have any enrolled subjects for this term.",
          data,
          suggestions: ['When is enrollment?', 'Can I enroll?'],
          source: 'tandikan',
          timestamp: new Date().toISOString(),
        };
      }
      const lines = load.map(
        (s, i) => `${i + 1}. **${s.subject_code}** — ${s.subject_title}\n   📅 ${s.schedule || 'No schedule'}`,
      );
      return {
        message: `📚 **Your enrolled subjects:**\n\n${lines.join('\n\n')}`,
        data,
        suggestions: ["What's my balance?", 'View grades'],
        source: 'tandikan',
        timestamp: new Date().toISOString(),
      };
    }

    case 'getStudentBalance': {
      const d = data as {
        total_assessed?: number;
        total_paid?: number;
        balance?: number;
      };
      const balance = d.balance || 0;
      const emoji = balance <= 0 ? '✅' : '💳';
      return {
        message: `${emoji} **Financial Summary:**\n\n| | Amount |\n|---|---:|\n| Total Assessed | ₱${(d.total_assessed || 0).toLocaleString()} |\n| Total Paid | ₱${(d.total_paid || 0).toLocaleString()} |\n| **Balance** | **₱${balance.toLocaleString()}** |`,
        data,
        suggestions: balance > 0 ? ['Pay my tuition', 'View assessment'] : ['View enrollment'],
        source: 'tandikan',
        timestamp: new Date().toISOString(),
      };
    }

    case 'getCurriculumStatus': {
      const d = data as {
        total_subjects_completed?: number;
        total_subjects_remaining?: number;
        total_units_completed?: number;
        curriculum?: string;
      };
      const pct =
        d.total_subjects_completed && d.total_subjects_remaining
          ? Math.round(
              (d.total_subjects_completed /
                (d.total_subjects_completed + d.total_subjects_remaining)) *
                100,
            )
          : 0;
      return {
        message: `📊 **Curriculum Progress** (${d.curriculum}):\n\n🎯 **${pct}% Complete**\n- ✅ ${d.total_subjects_completed || 0} subjects completed (${d.total_units_completed || 0} units)\n- 📋 ${d.total_subjects_remaining || 0} subjects remaining`,
        data,
        suggestions: ['What subjects should I take next?', 'Can I enroll?'],
        source: 'tandikan',
        timestamp: new Date().toISOString(),
      };
    }

    default:
      return {
        message: `📄 Here's the data from Tandikan:\n\`\`\`json\n${JSON.stringify(data, null, 2)}\n\`\`\``,
        data,
        source: 'tandikan',
        timestamp: new Date().toISOString(),
      };
  }
}

function composeBintanongResponse(result: ToolResult): ComposedResponse {
  const data = result.data as Record<string, unknown>;
  return {
    message:
      (data?.message as string) ||
      '🦝 Bintanong academic intelligence is not yet available. For academic policy questions, please contact the Registrar\'s Office.',
    data,
    suggestions: ['When is enrollment?', "What's my balance?"],
    source: 'bintanong',
    timestamp: new Date().toISOString(),
  };
}

function composeGoogleClassroomResponse(result: ToolResult): ComposedResponse {
  const data = result.data as {
    courses?: Array<{ id: string; name: string; section?: string }>;
    coursework?: Array<{ id: string; title: string; dueDate?: unknown }>;
    announcements?: Array<{ id: string; text: string }>;
    submissions?: Array<{ id: string; state?: string }>;
  };

  if (data?.courses) {
    if (data.courses.length === 0) {
      return {
        message: '📚 No active Google Classroom courses found.',
        data,
        suggestions: ["What's on Canvas?", 'View my subjects'],
        source: 'google-classroom',
        timestamp: new Date().toISOString(),
      };
    }
    const lines = data.courses.map((c, i) => `${i + 1}. **${c.name}**${c.section ? ` — ${c.section}` : ''}`);
    return {
      message: `📚 **Your Google Classroom courses:**\n\n${lines.join('\n')}`,
      data,
      suggestions: ['Show coursework for a course', 'View my subjects'],
      source: 'google-classroom',
      timestamp: new Date().toISOString(),
    };
  }

  if (data?.coursework) {
    if (data.coursework.length === 0) {
      return {
        message: '📚 No coursework found for this course.',
        data,
        suggestions: ['View my subjects'],
        source: 'google-classroom',
        timestamp: new Date().toISOString(),
      };
    }
    const lines = data.coursework.map((c, i) => `${i + 1}. **${c.title}**`);
    return {
      message: `📚 **Coursework:**\n\n${lines.join('\n')}`,
      data,
      suggestions: ['View my subjects'],
      source: 'google-classroom',
      timestamp: new Date().toISOString(),
    };
  }

  if (data?.announcements) {
    const lines = data.announcements.map((a, i) => `${i + 1}. ${a.text}`);
    return {
      message:
        data.announcements.length === 0
          ? '📚 No announcements for this course.'
          : `📚 **Announcements:**\n\n${lines.join('\n')}`,
      data,
      suggestions: ['View my subjects'],
      source: 'google-classroom',
      timestamp: new Date().toISOString(),
    };
  }

  return {
    message: `📄 Here's the data from Google Classroom:\n\`\`\`json\n${JSON.stringify(data, null, 2)}\n\`\`\``,
    data,
    suggestions: ['View my subjects'],
    source: 'google-classroom',
    timestamp: new Date().toISOString(),
  };
}

function composeCanvasResponse(result: ToolResult): ComposedResponse {
  return {
    message:
      '🎨 Canvas LMS integration is coming soon. Please visit your Canvas portal directly for now.',
    data: result.data,
    suggestions: ['Google Classroom assignments', 'View my subjects'],
    source: 'canvas',
    timestamp: new Date().toISOString(),
  };
}

function composeGoogleWorkspaceResponse(result: ToolResult): ComposedResponse {
  return {
    message:
      '📅 Google Workspace integration is coming soon. You can schedule meetings directly through Google Calendar for now.',
    data: result.data,
    suggestions: ['View my subjects', "What's my balance?"],
    source: 'google-workspace',
    timestamp: new Date().toISOString(),
  };
}

function composePaymentResponse(result: ToolResult): ComposedResponse {
  if (result.action === 'initiatePayment') {
    const d = result.data as {
      status?: string;
      balance?: number;
      gateways?: Array<{ name: string; available: boolean }>;
      paymentsPageUrl?: string;
    };

    if (d.status === 'settled') {
      return {
        message: "✅ You're all settled — no outstanding balance to pay.",
        data: result.data,
        suggestions: ["What's my curriculum progress?"],
        source: 'payments',
        timestamp: new Date().toISOString(),
      };
    }

    const availableGateways = (d.gateways ?? []).filter((g) => g.available).map((g) => g.name);
    const gatewayText =
      availableGateways.length > 0
        ? `Pay online via **${availableGateways.join(' or ')}** on the [Payments page](${d.paymentsPageUrl ?? '/dashboard/payments'}).`
        : `Online gateways aren't configured yet — please settle at the Cashier's Office, or visit the [Payments page](${d.paymentsPageUrl ?? '/dashboard/payments'}) for your assessment breakdown.`;

    return {
      message: `💳 You have an outstanding balance of ₱${(d.balance ?? 0).toLocaleString()}. ${gatewayText}`,
      data: result.data,
      suggestions: ['View assessment'],
      source: 'payments',
      timestamp: new Date().toISOString(),
    };
  }

  return {
    message: JSON.stringify(result.data, null, 2),
    data: result.data,
    suggestions: ["What's my balance?"],
    source: 'payments',
    timestamp: new Date().toISOString(),
  };
}

function composeError(result: ToolResult): ComposedResponse {
  return {
    message: `⚠️ Sorry, I encountered an issue: ${result.error || 'Unknown error'}. Please try again or rephrase your question.`,
    data: result.data,
    suggestions: ['When is enrollment?', "What's my balance?", 'Help'],
    source: result.tool,
    timestamp: new Date().toISOString(),
  };
}
