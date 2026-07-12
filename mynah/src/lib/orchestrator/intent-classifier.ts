/**
 * Mynah — Intent Classifier
 * Maps natural language user queries to tool invocations.
 *
 * Implementation:
 *   - Rule-based matching as the initial implementation
 *   - LLM-based classification via Hermes when available
 *
 * Matches all 10 example workflows from plan.md Section 4.3.
 */

import type { ClassifiedIntent, ToolName } from './types';

interface IntentPattern {
  patterns: RegExp[];
  tool: ToolName;
  action: string;
  paramExtractor?: (query: string) => Record<string, unknown>;
}

const INTENT_PATTERNS: IntentPattern[] = [
  // ─── Tandikan: Enrollment ─────────────────────────────────────────
  {
    patterns: [
      /when\s+(is|does)\s+(the\s+)?enrollment/i,
      /enrollment\s+(date|period|schedule|open)/i,
      /when\s+can\s+i\s+enroll/i,
      /enrollment\s+start/i,
    ],
    tool: 'tandikan',
    action: 'getEnrollmentPeriod',
  },
  {
    patterns: [
      /can\s+i\s+enroll/i,
      /am\s+i\s+eligible/i,
      /enrollment\s+eligib/i,
      /ready\s+to\s+enroll/i,
    ],
    tool: 'tandikan',
    action: 'getEnrollmentEligibility',
  },
  {
    patterns: [
      /what\s+(subjects?|classes)\s+(am\s+i|are\s+(you|we))\s+enrolled/i,
      /my\s+(current\s+)?(subjects?|load|classes|enrolled)/i,
      /student\s+load/i,
      /enrolled\s+(subjects?|in)/i,
    ],
    tool: 'tandikan',
    action: 'getStudentLoad',
  },
  {
    patterns: [
      /curriculum\s+(progress|status|check)/i,
      /how\s+(many|much)\s+(subjects?|units?)\s+(left|remaining|completed)/i,
      /what('s|\s+is)\s+my\s+curriculum/i,
      /progress\s+(in|on)\s+(my\s+)?(curriculum|program|degree)/i,
    ],
    tool: 'tandikan',
    action: 'getCurriculumStatus',
  },

  // ─── Tandikan: Finance ────────────────────────────────────────────
  {
    patterns: [
      /what('s|\s+is)\s+my\s+balance/i,
      /how\s+much\s+do\s+i\s+(owe|need\s+to\s+pay)/i,
      /assessment|tuition\s+(fee|balance)/i,
      /remaining\s+balance/i,
    ],
    tool: 'tandikan',
    action: 'getStudentBalance',
  },

  // ─── Payments ─────────────────────────────────────────────────────
  {
    patterns: [
      /pay\s+(my\s+)?(tuition|fees|balance)/i,
      /make\s+(a\s+)?payment/i,
      /paymongo|paypal|qr\s*(ph|code)/i,
      /how\s+(to|do\s+i)\s+pay/i,
    ],
    tool: 'payments',
    action: 'initiatePayment',
  },

  // ─── Google Classroom ─────────────────────────────────────────────
  {
    patterns: [
      /classroom\s+(assignment|activity|activities|work)/i,
      /google\s+classroom/i,
      /what('s|\s+(are|is))\s+(my\s+)?(classroom|gcr)\s+(assignment|activit)/i,
      /pending\s+(assignments?|activities?)/i,
    ],
    tool: 'google-classroom',
    action: 'getCoursework',
  },

  // ─── Canvas LMS ───────────────────────────────────────────────────
  {
    patterns: [
      /canvas\s+(assignment|course|activity|what)/i,
      /what('s|\s+(is|are))\s+(on\s+)?canvas/i,
      /canvas\s+lms/i,
    ],
    tool: 'canvas',
    action: 'getAssignments',
  },

  // ─── Google Workspace ─────────────────────────────────────────────
  {
    patterns: [
      /schedule\s+(a\s+)?meet/i,
      /google\s+meet/i,
      /create\s+(a\s+)?(meeting|meet|video\s+call)/i,
      /calendar\s+(event|schedule)/i,
    ],
    tool: 'google-workspace',
    action: 'createMeet',
  },

  // ─── Bintanong (Academic Intelligence) ────────────────────────────
  {
    patterns: [
      /polic(y|ies)/i,
      /regulation|rule|guideline/i,
      /what\s+(is|are)\s+the\s+(enrollment|academic)\s+(polic|rule|regulation)/i,
      /university\s+(polic|rule|regulation)/i,
      /ched\s+(memo|memorandum|order)/i,
    ],
    tool: 'bintanong',
    action: 'queryPolicy',
  },
];

/**
 * Classify user intent using rule-based pattern matching.
 * Falls through to Bintanong (general knowledge) if no pattern matches.
 */
export function classifyIntent(query: string): ClassifiedIntent {
  const normalizedQuery = query.trim().toLowerCase();

  for (const pattern of INTENT_PATTERNS) {
    for (const regex of pattern.patterns) {
      if (regex.test(normalizedQuery)) {
        return {
          tool: pattern.tool,
          action: pattern.action,
          params: pattern.paramExtractor
            ? pattern.paramExtractor(query)
            : {},
          confidence: 0.85,
          rawQuery: query,
        };
      }
    }
  }

  // Default: route to Bintanong for general academic queries
  return {
    tool: 'bintanong',
    action: 'queryGeneral',
    params: { query },
    confidence: 0.3,
    rawQuery: query,
  };
}

/**
 * LLM-based intent classification via Hermes.
 * TODO: Activate when Hermes endpoint is configured.
 *
 * This would send the query to Hermes with a structured prompt
 * and parse the JSON response into a ClassifiedIntent.
 */
export async function classifyIntentWithLLM(
  query: string,
): Promise<ClassifiedIntent> {
  const hermesUrl = process.env.HERMES_API_URL;
  const hermesModel = process.env.HERMES_MODEL;

  if (!hermesUrl || hermesUrl.includes('localhost:11434')) {
    // Hermes not configured — fall back to rule-based
    return classifyIntent(query);
  }

  // TODO: Implement Hermes LLM call
  // const response = await fetch(hermesUrl, {
  //   method: 'POST',
  //   headers: { 'Content-Type': 'application/json' },
  //   body: JSON.stringify({
  //     model: hermesModel,
  //     prompt: buildClassificationPrompt(query),
  //     stream: false,
  //   }),
  // });
  // const result = await response.json();
  // return parseHermesResponse(result);

  return classifyIntent(query);
}
