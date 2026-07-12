/**
 * POST /api/payments/paymongo — create a QRPH payment intent for the student
 * to scan. GET /api/payments/paymongo — poll intent status; on "succeeded",
 * record the payment to Tandikan (`payment_method: PAYMONGO`).
 *
 * Stateless: the client holds the intent id + billing context and passes it
 * back on the GET so this route needs no database of its own.
 */

import { NextRequest, NextResponse } from "next/server";

import { isPaymongoConfigured } from "@/lib/payments/config";
import { createQrphIntent, getPaymentIntentStatus } from "@/lib/payments/paymongo";
import { recordPayment } from "@/lib/payments/record";

interface CreateBody {
  studentId: string;
  studentName: string;
  studentEmail: string;
  academicYearTermId: number;
  amount: number;
  description?: string;
}

export async function POST(request: NextRequest) {
  if (!isPaymongoConfigured()) {
    return NextResponse.json(
      { error: "PayMongo is not configured. Set PAYMONGO_SECRET_KEY to enable QRPH payments." },
      { status: 503 },
    );
  }

  try {
    const body = (await request.json()) as CreateBody;
    if (!body.studentId || !body.amount || !body.academicYearTermId) {
      return NextResponse.json({ error: "studentId, amount, and academicYearTermId are required." }, { status: 400 });
    }

    const intent = await createQrphIntent(body.amount, body.description ?? "Tandikan tuition payment", {
      name: body.studentName || body.studentId,
      email: body.studentEmail || "student@example.com",
    });

    return NextResponse.json(intent);
  } catch (error) {
    const message = error instanceof Error ? error.message : "Failed to create PayMongo payment intent.";
    return NextResponse.json({ error: message }, { status: 502 });
  }
}

export async function GET(request: NextRequest) {
  if (!isPaymongoConfigured()) {
    return NextResponse.json({ error: "PayMongo is not configured." }, { status: 503 });
  }

  const { searchParams } = new URL(request.url);
  const paymentIntentId = searchParams.get("paymentIntentId");
  const studentId = searchParams.get("studentId");
  const academicYearTermId = searchParams.get("academicYearTermId");
  const amount = searchParams.get("amount");

  if (!paymentIntentId || !studentId || !academicYearTermId || !amount) {
    return NextResponse.json(
      { error: "paymentIntentId, studentId, academicYearTermId, and amount are required." },
      { status: 400 },
    );
  }

  try {
    const status = await getPaymentIntentStatus(paymentIntentId);

    if (status === "succeeded") {
      const payment = await recordPayment({
        studentId,
        academicYearTermId: Number(academicYearTermId),
        amount: Number(amount),
        paymentMethod: "PAYMONGO",
        referenceNo: paymentIntentId,
      });
      return NextResponse.json({ status, payment });
    }

    return NextResponse.json({ status, payment: null });
  } catch (error) {
    const message = error instanceof Error ? error.message : "Failed to verify PayMongo payment.";
    return NextResponse.json({ error: message }, { status: 502 });
  }
}
