"use client";

import { useState } from "react";

import { AlertCircle, CheckCircle2 } from "lucide-react";

import { ApiFallback } from "@/components/tubbataha/api-fallback";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useTandikan } from "@/hooks/use-tandikan";
import { api, ApiError, type Paginated } from "@/lib/api";
import { useCurrentStudentId } from "@/lib/auth";
import { formatCurrency } from "@/lib/utils";

import { SectionPicker } from "./section-picker";

interface AcademicYearTerm {
  id: number;
  academic_year: string;
  term: string;
  is_active: boolean;
}

interface EnrollResult {
  is_eligible: boolean;
  enrollment_id?: number;
  cor_id?: number;
  assessment_total?: number;
  is_late?: boolean;
  warnings?: string[];
  blocking_reasons?: string[];
}

export function EnrollPanel() {
  const { studentId, isLoaded: authLoaded } = useCurrentStudentId();
  const { data: terms, error: termsError, loading: termsLoading } = useTandikan(() =>
    api.get<Paginated<AcademicYearTerm>>("/setup/academic-year-terms/", { is_active: true }),
  );
  const [selected, setSelected] = useState<number[]>([]);
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState<EnrollResult | null>(null);
  const [submitError, setSubmitError] = useState<unknown>(null);

  const activeTerm = terms?.results[0];

  function toggle(sectionId: number) {
    setSelected((prev) => (prev.includes(sectionId) ? prev.filter((id) => id !== sectionId) : [...prev, sectionId]));
  }

  async function handleEnroll() {
    if (!activeTerm || selected.length === 0 || !studentId) return;
    setSubmitting(true);
    setSubmitError(null);
    setResult(null);
    try {
      const response = await api.post<EnrollResult>("/enrollment/enroll/", {
        student_id: studentId,
        academic_year_term_id: activeTerm.id,
        section_ids: selected,
      });
      setResult(response);
      setSelected([]);
    } catch (error) {
      if (error instanceof ApiError && error.status === 400 && error.body) {
        setResult(error.body as EnrollResult);
      } else {
        setSubmitError(error);
      }
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Enroll in Sections</CardTitle>
        <CardDescription>Select your sections for the active term, then submit.</CardDescription>
      </CardHeader>
      <CardContent className="flex flex-col gap-4">
        {termsLoading && <Skeleton className="h-8 w-full" />}
        {!termsLoading && Boolean(termsError) && <ApiFallback error={termsError} />}
        {!termsLoading && !termsError && !activeTerm && (
          <p className="text-muted-foreground text-sm">No active academic term found.</p>
        )}
        {activeTerm && <SectionPicker selected={selected} onToggle={toggle} />}

        {result && (
          <Alert variant={result.is_eligible ? "default" : "destructive"}>
            {result.is_eligible ? <CheckCircle2 /> : <AlertCircle />}
            <AlertTitle>{result.is_eligible ? "Enrollment successful" : "Enrollment failed"}</AlertTitle>
            <AlertDescription>
              {result.is_eligible ? (
                <p>
                  Assessment total: {formatCurrency(result.assessment_total ?? 0, { currency: "PHP", locale: "en-PH" })}
                  {result.is_late ? " (late enrollment fee applied)" : ""}
                </p>
              ) : (
                <ul className="list-inside list-disc">
                  {(result.blocking_reasons ?? []).map((reason) => (
                    <li key={reason}>{reason}</li>
                  ))}
                </ul>
              )}
            </AlertDescription>
          </Alert>
        )}
        {Boolean(submitError) && <ApiFallback error={submitError} />}
      </CardContent>
      <CardFooter>
        <Button onClick={handleEnroll} disabled={!activeTerm || selected.length === 0 || submitting || !authLoaded || !studentId}>
          {submitting ? "Submitting…" : `Enroll (${selected.length} section${selected.length === 1 ? "" : "s"})`}
        </Button>
      </CardFooter>
    </Card>
  );
}
