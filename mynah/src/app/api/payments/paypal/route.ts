/**
 * POST /api/payments/paypal — create ("create") or capture ("capture") a
 * PayPal sandbox order. On successful capture, records the payment to
 * Tandikan (`payment_method: PAYPAL`).
 */

import { NextRequest, NextResponse } from "next/server";

import { isPaypalConfigured } from "@/lib/payments/config";
import { captureOrder, createOrder } from "@/lib/payments/paypal";
import { recordPayment } from "@/lib/payments/record";

interface CreateBody {
  action: "create";
  amount: number;
  description?: string;
  returnUrl: string;
  cancelUrl: string;
}

interface CaptureBody {
  action: "capture";
  orderId: string;
  studentId: string;
  academicYearTermId: number;
  amount: number;
}

type PaypalRequestBody = CreateBody | CaptureBody;

export async function POST(request: NextRequest) {
  if (!isPaypalConfigured()) {
    return NextResponse.json(
      { error: "PayPal is not configured. Set PAYPAL_CLIENT_ID and PAYPAL_SECRET to enable PayPal payments." },
      { status: 503 },
    );
  }

  try {
    const body = (await request.json()) as PaypalRequestBody;

    if (body.action === "create") {
      if (!body.amount || !body.returnUrl || !body.cancelUrl) {
        return NextResponse.json({ error: "amount, returnUrl, and cancelUrl are required." }, { status: 400 });
      }
      const order = await createOrder(
        body.amount,
        body.description ?? "Tandikan tuition payment",
        body.returnUrl,
        body.cancelUrl,
      );
      return NextResponse.json(order);
    }

    if (body.action === "capture") {
      if (!body.orderId || !body.studentId || !body.academicYearTermId || !body.amount) {
        return NextResponse.json(
          { error: "orderId, studentId, academicYearTermId, and amount are required." },
          { status: 400 },
        );
      }
      const captured = await captureOrder(body.orderId);

      if (captured.status === "COMPLETED") {
        const payment = await recordPayment({
          studentId: body.studentId,
          academicYearTermId: body.academicYearTermId,
          amount: captured.amount ?? body.amount,
          paymentMethod: "PAYPAL",
          referenceNo: captured.captureId ?? captured.orderId,
        });
        return NextResponse.json({ ...captured, payment });
      }

      return NextResponse.json({ ...captured, payment: null });
    }

    return NextResponse.json({ error: 'action must be "create" or "capture".' }, { status: 400 });
  } catch (error) {
    const message = error instanceof Error ? error.message : "PayPal request failed.";
    return NextResponse.json({ error: message }, { status: 502 });
  }
}
