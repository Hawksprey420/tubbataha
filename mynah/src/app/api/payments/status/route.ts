/**
 * GET /api/payments/status — which sandbox gateways are actually configured.
 * The client needs this to disable buttons up front (never a crash on click)
 * without ever seeing the secret keys themselves.
 */

import { NextResponse } from "next/server";

import { isPaymongoConfigured, isPaypalConfigured } from "@/lib/payments/config";

export async function GET() {
  return NextResponse.json({
    paymongo: isPaymongoConfigured(),
    paypal: isPaypalConfigured(),
  });
}
