"use client";

import { CheckCircle2, XCircle } from "lucide-react";

import { ApiFallback } from "@/components/tubbataha/api-fallback";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Skeleton } from "@/components/ui/skeleton";
import { useTandikan } from "@/hooks/use-tandikan";
import { api } from "@/lib/api";
import { useCurrentStudentId } from "@/lib/auth";

export interface EnrollmentEligibility {
  student_id: string;
  student_name: string;
  term: string;
  is_eligible: boolean;
  blocking_reasons: string[];
  warnings: string[];
}

export function EligibilityBanner({ onEligibility }: { onEligibility?: (e: EnrollmentEligibility) => void }) {
  const { studentId, isLoaded: authLoaded } = useCurrentStudentId();
  const { data, error, loading } = useTandikan(
    () =>
      studentId
        ? api.get<EnrollmentEligibility>(`/ai/enrollment-eligibility/${studentId}/`)
        : new Promise<EnrollmentEligibility>(() => {}),
    [studentId],
  );

  if (data && onEligibility) onEligibility(data);

  if (!authLoaded || loading) return <Skeleton className="h-20 w-full" />;
  if (error) return <ApiFallback error={error} />;
  if (!data) return null;

  return (
    <Alert variant={data.is_eligible ? "default" : "destructive"}>
      {data.is_eligible ? <CheckCircle2 /> : <XCircle />}
      <AlertTitle>{data.is_eligible ? "You're eligible to enroll" : "Not yet eligible to enroll"}</AlertTitle>
      <AlertDescription>
        <p>
          {data.student_name} · {data.term}
        </p>
        {data.blocking_reasons.length > 0 && (
          <ul className="list-inside list-disc">
            {data.blocking_reasons.map((reason) => (
              <li key={reason}>{reason}</li>
            ))}
          </ul>
        )}
        {data.warnings.length > 0 && (
          <ul className="list-inside list-disc">
            {data.warnings.map((warning) => (
              <li key={warning}>{warning}</li>
            ))}
          </ul>
        )}
      </AlertDescription>
    </Alert>
  );
}
