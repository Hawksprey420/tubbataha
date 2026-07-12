/**
 * POST /api/orchestrate
 * Main orchestration endpoint.
 *
 * Flow: User input → Intent Classifier → Tool Router → Response Composer → User
 */

import { NextRequest, NextResponse } from 'next/server';
import { classifyIntent } from '@/lib/orchestrator/intent-classifier';
import { dispatch } from '@/lib/orchestrator/tool-router';
import { compose } from '@/lib/orchestrator/response-composer';
import type { OrchestrationRequest, OrchestrationResponse } from '@/lib/orchestrator/types';

export async function POST(request: NextRequest) {
  const startTime = Date.now();

  try {
    const body: OrchestrationRequest = await request.json();

    if (!body.message || typeof body.message !== 'string') {
      return NextResponse.json(
        { error: 'Missing or invalid "message" field.' },
        { status: 400 },
      );
    }

    // Step 1: Classify intent
    const intent = classifyIntent(body.message);

    // Step 2: Dispatch to tool
    const toolResult = await dispatch(intent);

    // Step 3: Compose response
    const response = compose(toolResult);

    const result: OrchestrationResponse = {
      response,
      intent,
      toolResult,
      processingTimeMs: Date.now() - startTime,
    };

    return NextResponse.json(result);
  } catch (error) {
    const errorMessage =
      error instanceof Error ? error.message : 'Internal server error';

    return NextResponse.json(
      { error: errorMessage },
      { status: 500 },
    );
  }
}
