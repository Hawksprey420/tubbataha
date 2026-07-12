/**
 * Records a completed gateway payment back to Tandikan so it shows up in the
 * student's balance/ledger. Server-side only — called from the payment API
 * routes after a PayMongo/PayPal payment actually succeeds.
 */

const API_URL = process.env.NEXT_PUBLIC_TANDIKAN_API_URL ?? "http://localhost:8000/api/v1";

export type GatewayPaymentMethod = "PAYMONGO" | "PAYPAL";

export interface RecordPaymentInput {
  studentId: string;
  academicYearTermId: number;
  amount: number;
  paymentMethod: GatewayPaymentMethod;
  referenceNo: string;
}

export interface RecordedPayment {
  id: number;
  student: number;
  academic_year_term: number;
  amount: string;
  payment_method: GatewayPaymentMethod;
  reference_no: string;
  paid_at: string;
}

/**
 * `Payment.student` is the numeric Django PK, not the student_id business
 * key, so this resolves the PK first — same lookup used by the Grades and
 * Payments pages on the frontend (`/students/?search={studentId}`).
 */
async function resolveStudentPk(studentId: string): Promise<number> {
  const res = await fetch(`${API_URL}/students/?search=${encodeURIComponent(studentId)}`, {
    headers: { "Content-Type": "application/json" },
  });
  if (!res.ok) {
    throw new Error(`Failed to resolve student ${studentId} (${res.status})`);
  }
  const body = (await res.json()) as { results: Array<{ id: number; student_id: string }> };
  const match = body.results.find((s) => s.student_id === studentId);
  if (!match) {
    throw new Error(`Student ${studentId} not found`);
  }
  return match.id;
}

export async function recordPayment(input: RecordPaymentInput): Promise<RecordedPayment> {
  const studentPk = await resolveStudentPk(input.studentId);

  const res = await fetch(`${API_URL}/cashier/payments/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      student: studentPk,
      academic_year_term: input.academicYearTermId,
      amount: input.amount,
      payment_method: input.paymentMethod,
      reference_no: input.referenceNo,
    }),
  });

  const body = await res.json().catch(() => null);
  if (!res.ok) {
    throw new Error(`Failed to record payment to Tandikan (${res.status}): ${JSON.stringify(body)}`);
  }
  return body as RecordedPayment;
}
