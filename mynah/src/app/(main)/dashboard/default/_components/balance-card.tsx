"use client";

import { Banknote } from "lucide-react";

import { ApiFallback } from "@/components/tubbataha/api-fallback";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useTandikan } from "@/hooks/use-tandikan";
import { api } from "@/lib/api";
import { useCurrentStudentId } from "@/lib/auth";
import { formatCurrency } from "@/lib/utils";

interface StudentBalance {
  student_id: string;
  total_assessed: string | number;
  total_paid: string | number;
  balance: string | number;
  term: string;
}

export function BalanceCard() {
  const { studentId, isLoaded: authLoaded } = useCurrentStudentId();
  const { data, error, loading } = useTandikan(
    () => (studentId ? api.get<StudentBalance>(`/ai/student-balance/${studentId}/`) : new Promise<StudentBalance>(() => {})),
    [studentId],
  );

  const isLoading = !authLoaded || loading;
  const balance = data ? Number(data.balance) : 0;

  return (
    <Card>
      <CardHeader>
        <CardTitle>
          <div className="flex size-7 items-center justify-center rounded-lg border bg-muted text-muted-foreground">
            <Banknote className="size-4" />
          </div>
        </CardTitle>
        <CardDescription>Outstanding Balance</CardDescription>
      </CardHeader>
      <CardContent className="flex flex-col gap-2">
        {isLoading && <Skeleton className="h-9 w-32" />}
        {!isLoading && Boolean(error) && <ApiFallback error={error} />}
        {!isLoading && !error && data && (
          <>
            <div className="flex flex-wrap items-center gap-2">
              <div className="font-medium text-2xl leading-none tracking-tight">
                {formatCurrency(balance, { currency: "PHP", locale: "en-PH" })}
              </div>
              <Badge variant={balance > 0 ? "destructive" : "default"}>{balance > 0 ? "Unpaid" : "Settled"}</Badge>
            </div>
            <p className="text-muted-foreground text-sm">
              {formatCurrency(Number(data.total_paid), { currency: "PHP", locale: "en-PH" })} paid of{" "}
              {formatCurrency(Number(data.total_assessed), { currency: "PHP", locale: "en-PH" })} · {data.term}
            </p>
          </>
        )}
      </CardContent>
    </Card>
  );
}
