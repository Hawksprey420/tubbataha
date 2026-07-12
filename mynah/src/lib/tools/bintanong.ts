/**
 * Tool B: Bintanong (503 Stub)
 * Returns fallback message until Phase 3 connects the real Bintanong service.
 *
 * Wire-in checklist (plan.md lines 903-909):
 * 1. Replace stub with actual Bintanong service URL
 * 2. Activate real HTTP client
 * 3. Add intent classification for policy/curriculum queries
 */

export async function execute(
  action: string,
  params: Record<string, unknown>,
): Promise<unknown> {
  // TODO: Replace with actual Bintanong API call when Phase 3 is ready
  // const bintanongUrl = process.env.BINTANONG_API_URL;
  // const response = await fetch(`${bintanongUrl}/query/`, { ... });

  return {
    status: 'service_unavailable',
    message:
      '🦝 Bintanong academic intelligence is not yet available. ' +
      'For academic policy questions, please contact the Registrar\'s Office ' +
      'or visit the university website.',
    fallback: true,
    query: params.query || action,
  };
}
