/**
 * Tool F: Payment Gateway
 * Checks the student's live balance against Tandikan, then reports which
 * sandbox gateways (PayMongo QRPH / PayPal) are actually configured. The
 * scan-a-QR / approve-and-capture flow itself happens on the Payments page
 * (`/dashboard/payments`), since a chat bubble can't render a live QR code —
 * this tool's job is to tell the user their balance and point them there.
 */

import { getCurrentStudentIdServer, getTandikanAuthHeader } from "@/lib/auth-server";
import { isPaymongoConfigured, isPaypalConfigured } from "@/lib/payments/config";
import { getPaymentIntentStatus } from "@/lib/payments/paymongo";

const API_URL = process.env.NEXT_PUBLIC_TANDIKAN_API_URL || "http://localhost:8000/api/v1";

async function fetchTandikan(path: string): Promise<unknown> {
  const authHeader = await getTandikanAuthHeader();
  const res = await fetch(`${API_URL}${path}`, {
    headers: { "Content-Type": "application/json", ...authHeader },
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`Tandikan API error (${res.status}): ${text}`);
  }
  return res.json();
}

interface StudentBalance {
  student_id: string;
  total_assessed: number;
  total_paid: number;
  balance: number;
  term: string | null;
}

export async function execute(action: string, params: Record<string, unknown>): Promise<unknown> {
  switch (action) {
    case "initiatePayment": {
      const studentId = (params.studentId as string) || (await getCurrentStudentIdServer());
      const balance = (await fetchTandikan(`/ai/student-balance/${studentId}/`)) as StudentBalance;

      const gateways = [
        { name: "PayMongo QRPH", method: "PAYMONGO", available: isPaymongoConfigured() },
        { name: "PayPal Sandbox", method: "PAYPAL", available: isPaypalConfigured() },
        { name: "Cash (Cashier's Office)", method: "CASH", available: true },
      ];

      return {
        status: balance.balance > 0 ? "balance_due" : "settled",
        balance: balance.balance,
        term: balance.term,
        gateways,
        paymentsPageUrl: "/dashboard/payments",
      };
    }

    case "getPaymentStatus": {
      const paymentIntentId = params.paymentIntentId as string | undefined;
      if (paymentIntentId && isPaymongoConfigured()) {
        const status = await getPaymentIntentStatus(paymentIntentId);
        return { status, gateway: "PAYMONGO" };
      }
      return {
        status: "unknown",
        message: "No payment reference given, or the gateway isn't configured yet.",
      };
    }

    default:
      return { status: "stub", message: `Payment action "${action}" not yet implemented.` };
  }
}
