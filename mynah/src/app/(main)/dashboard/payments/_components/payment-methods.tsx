"use client";

import { useState } from "react";

import { CreditCard, Loader2, QrCode } from "lucide-react";

import { ApiFallback } from "@/components/tubbataha/api-fallback";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Skeleton } from "@/components/ui/skeleton";
import { useTandikan } from "@/hooks/use-tandikan";
import { api, type Paginated } from "@/lib/api";
import { useCurrentStudentId } from "@/lib/auth";
import { formatCurrency } from "@/lib/utils";

interface AcademicYearTerm {
  id: number;
  academic_year: string;
  term: string;
  is_active: boolean;
}

interface StudentRecord {
  id: number;
  student_id: string;
  first_name: string;
  last_name: string;
  email: string;
}

interface StudentBalance {
  student_id: string;
  total_assessed: number;
  total_paid: number;
  balance: number;
  term: string | null;
}

interface GatewayStatus {
  paymongo: boolean;
  paypal: boolean;
}

type FlowState =
  | { stage: "idle" }
  | { stage: "qrph"; paymentIntentId: string; qrImageUrl: string | null }
  | { stage: "paypal"; orderId: string; approveUrl: string | null; capturing: boolean }
  | { stage: "success"; method: "PAYMONGO" | "PAYPAL" }
  | { stage: "error"; message: string };

const POLL_INTERVAL_MS = 3000;
const POLL_MAX_ATTEMPTS = 100; // ~5 minutes

export function PaymentMethods() {
  const { studentId, isLoaded: authLoaded } = useCurrentStudentId();

  const {
    data: students,
    error: studentError,
    loading: studentLoading,
  } = useTandikan(
    () =>
      studentId
        ? api.get<Paginated<StudentRecord>>("/students/", { search: studentId })
        : new Promise<Paginated<StudentRecord>>(() => {}),
    [studentId],
  );
  const student = students?.results.find((s) => s.student_id === studentId);

  const { data: terms, error: termsError, loading: termsLoading } = useTandikan(() =>
    api.get<Paginated<AcademicYearTerm>>("/setup/academic-year-terms/", { is_active: true }),
  );
  const activeTerm = terms?.results[0];

  const {
    data: balance,
    error: balanceError,
    loading: balanceLoading,
    refetch: refetchBalance,
  } = useTandikan(
    () => (studentId ? api.get<StudentBalance>(`/ai/student-balance/${studentId}/`) : new Promise<StudentBalance>(() => {})),
    [studentId],
  );

  const { data: gatewayStatus, loading: statusLoading } = useTandikan(
    () => fetch("/api/payments/status").then((res) => res.json() as Promise<GatewayStatus>),
    [],
  );

  const [flow, setFlow] = useState<FlowState>({ stage: "idle" });

  const isLoading = !authLoaded || studentLoading || termsLoading || balanceLoading || statusLoading;
  const anyError = studentError ?? termsError ?? balanceError;
  const amountDue = balance?.balance ?? 0;

  async function startQrph() {
    if (!activeTerm || !student || !studentId) return;
    setFlow({ stage: "qrph", paymentIntentId: "", qrImageUrl: null });
    try {
      const res = await fetch("/api/payments/paymongo", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          studentId,
          studentName: `${student.first_name} ${student.last_name}`,
          studentEmail: student.email || `${studentId}@tandikan.local`,
          academicYearTermId: activeTerm.id,
          amount: amountDue,
          description: `Tuition payment — ${activeTerm.academic_year} ${activeTerm.term}`,
        }),
      });
      const body = await res.json();
      if (!res.ok) {
        setFlow({ stage: "error", message: body.error ?? "Failed to create PayMongo payment." });
        return;
      }
      setFlow({ stage: "qrph", paymentIntentId: body.paymentIntentId, qrImageUrl: body.qrImageUrl });
      pollQrph(body.paymentIntentId, studentId, activeTerm.id, 0);
    } catch (error) {
      setFlow({ stage: "error", message: error instanceof Error ? error.message : "Failed to create PayMongo payment." });
    }
  }

  async function pollQrph(paymentIntentId: string, studentIdForPoll: string, academicYearTermId: number, attempt: number) {
    if (attempt >= POLL_MAX_ATTEMPTS) {
      setFlow({
        stage: "error",
        message: "Timed out waiting for QR payment confirmation. The QR code may have expired — try again.",
      });
      return;
    }
    try {
      const params = new URLSearchParams({
        paymentIntentId,
        studentId: studentIdForPoll,
        academicYearTermId: String(academicYearTermId),
        amount: String(amountDue),
      });
      const res = await fetch(`/api/payments/paymongo?${params.toString()}`);
      const body = await res.json();
      if (!res.ok) {
        setFlow({ stage: "error", message: body.error ?? "Failed to verify PayMongo payment." });
        return;
      }
      if (body.status === "succeeded") {
        setFlow({ stage: "success", method: "PAYMONGO" });
        refetchBalance();
        return;
      }
      setTimeout(() => pollQrph(paymentIntentId, studentIdForPoll, academicYearTermId, attempt + 1), POLL_INTERVAL_MS);
    } catch (error) {
      setFlow({ stage: "error", message: error instanceof Error ? error.message : "Failed to verify PayMongo payment." });
    }
  }

  async function startPaypal() {
    if (!activeTerm) return;
    setFlow({ stage: "paypal", orderId: "", approveUrl: null, capturing: false });
    try {
      const res = await fetch("/api/payments/paypal", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          action: "create",
          amount: amountDue,
          description: `Tuition payment — ${activeTerm.academic_year} ${activeTerm.term}`,
          returnUrl: window.location.href,
          cancelUrl: window.location.href,
        }),
      });
      const body = await res.json();
      if (!res.ok) {
        setFlow({ stage: "error", message: body.error ?? "Failed to create PayPal order." });
        return;
      }
      setFlow({ stage: "paypal", orderId: body.orderId, approveUrl: body.approveUrl, capturing: false });
      if (body.approveUrl) window.open(body.approveUrl, "_blank", "noopener,noreferrer");
    } catch (error) {
      setFlow({ stage: "error", message: error instanceof Error ? error.message : "Failed to create PayPal order." });
    }
  }

  async function capturePaypal() {
    if (flow.stage !== "paypal" || !activeTerm) return;
    setFlow({ ...flow, capturing: true });
    try {
      const res = await fetch("/api/payments/paypal", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          action: "capture",
          orderId: flow.orderId,
          studentId,
          academicYearTermId: activeTerm.id,
          amount: amountDue,
        }),
      });
      const body = await res.json();
      if (!res.ok) {
        setFlow({ stage: "error", message: body.error ?? "Failed to capture PayPal order." });
        return;
      }
      if (body.status === "COMPLETED") {
        setFlow({ stage: "success", method: "PAYPAL" });
        refetchBalance();
      } else {
        setFlow({
          stage: "error",
          message: `PayPal order status: ${body.status}. Approve the payment in the PayPal tab, then try again.`,
        });
      }
    } catch (error) {
      setFlow({ stage: "error", message: error instanceof Error ? error.message : "Failed to capture PayPal order." });
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>
          <div className="flex size-7 items-center justify-center rounded-lg border bg-muted text-muted-foreground">
            <CreditCard className="size-4" />
          </div>
        </CardTitle>
        <CardDescription>Pay Online</CardDescription>
      </CardHeader>
      <CardContent className="flex flex-col gap-4">
        {isLoading && <Skeleton className="h-40 w-full" />}
        {!isLoading && Boolean(anyError) && <ApiFallback error={anyError} />}

        {!isLoading && !anyError && (
          <>
            <div className="flex items-center justify-between">
              <span className="text-muted-foreground text-sm">Outstanding balance</span>
              <span className="font-medium text-lg">
                {formatCurrency(amountDue, { currency: "PHP", locale: "en-PH" })}
              </span>
            </div>

            {amountDue <= 0 ? (
              <p className="text-muted-foreground text-sm">You&apos;re all settled — no balance due.</p>
            ) : (
              <div className="flex flex-col gap-2">
                <GatewayRow
                  name="PayMongo QRPH"
                  available={Boolean(gatewayStatus?.paymongo)}
                  hint="Set PAYMONGO_SECRET_KEY to enable"
                  onClick={startQrph}
                  disabled={!activeTerm || !student || flow.stage === "qrph"}
                />
                <GatewayRow
                  name="PayPal Sandbox"
                  available={Boolean(gatewayStatus?.paypal)}
                  hint="Set PAYPAL_CLIENT_ID and PAYPAL_SECRET to enable"
                  onClick={startPaypal}
                  disabled={!activeTerm || flow.stage === "paypal"}
                />
                <div className="flex items-center justify-between rounded-lg border px-3 py-2 text-sm">
                  <span>Cash (Cashier&apos;s Office)</span>
                  <Badge>Available</Badge>
                </div>
              </div>
            )}

            {flow.stage === "paypal" && flow.orderId && (
              <Alert>
                <AlertTitle>Complete payment in the PayPal tab</AlertTitle>
                <AlertDescription className="flex flex-col gap-2">
                  <span>Approve the order in the PayPal window that just opened, then confirm below.</span>
                  <Button size="sm" onClick={capturePaypal} disabled={flow.capturing}>
                    {flow.capturing && <Loader2 className="size-4 animate-spin" />}
                    I&apos;ve approved the payment
                  </Button>
                </AlertDescription>
              </Alert>
            )}

            {flow.stage === "success" && (
              <Alert>
                <AlertTitle>Payment recorded</AlertTitle>
                <AlertDescription>
                  Your {flow.method === "PAYMONGO" ? "PayMongo QRPH" : "PayPal"} payment was captured and recorded to
                  your account.
                </AlertDescription>
              </Alert>
            )}

            {flow.stage === "error" && (
              <Alert variant="destructive">
                <AlertTitle>Payment failed</AlertTitle>
                <AlertDescription>{flow.message}</AlertDescription>
              </Alert>
            )}
          </>
        )}
      </CardContent>

      <Dialog open={flow.stage === "qrph"} onOpenChange={(open) => !open && setFlow({ stage: "idle" })}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Scan to pay with QRPH</DialogTitle>
            <DialogDescription>
              Scan this code with any QRPH-enabled banking or e-wallet app. This dialog closes automatically once
              payment is confirmed.
            </DialogDescription>
          </DialogHeader>
          {flow.stage === "qrph" && flow.qrImageUrl ? (
            // eslint-disable-next-line @next/next/no-img-element -- external PayMongo-hosted QR image, not a local asset
            <img src={flow.qrImageUrl} alt="PayMongo QRPH code" className="mx-auto h-64 w-64" />
          ) : (
            <div className="flex h-64 items-center justify-center">
              <Loader2 className="size-8 animate-spin text-muted-foreground" />
            </div>
          )}
          <p className="flex items-center justify-center gap-1 text-center text-muted-foreground text-sm">
            <QrCode className="size-4" />
            Waiting for confirmation…
          </p>
        </DialogContent>
      </Dialog>
    </Card>
  );
}

function GatewayRow({
  name,
  available,
  hint,
  onClick,
  disabled,
}: {
  name: string;
  available: boolean;
  hint: string;
  onClick: () => void;
  disabled: boolean;
}) {
  return (
    <div className="flex flex-col gap-1 rounded-lg border px-3 py-2">
      <div className="flex items-center justify-between">
        <span className="text-sm">{name}</span>
        {available ? (
          <Button size="sm" onClick={onClick} disabled={disabled}>
            Pay now
          </Button>
        ) : (
          <Badge variant="secondary">Not configured</Badge>
        )}
      </div>
      {!available && <span className="text-muted-foreground text-xs">{hint}</span>}
    </div>
  );
}
