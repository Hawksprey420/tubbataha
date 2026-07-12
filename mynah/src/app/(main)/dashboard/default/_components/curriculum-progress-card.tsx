"use client";

import { GraduationCap } from "lucide-react";

import { ApiFallback } from "@/components/tubbataha/api-fallback";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Skeleton } from "@/components/ui/skeleton";
import { useTandikan } from "@/hooks/use-tandikan";
import { api } from "@/lib/api";
import { useCurrentStudentId } from "@/lib/auth";

interface CurriculumSubject {
  subject_code: string;
  subject_title: string;
  units: number;
  year_level: number;
  term: number;
}

interface CurriculumStatus {
  student_id: string;
  curriculum: string;
  completed: CurriculumSubject[];
  remaining: CurriculumSubject[];
  total_units_completed: number;
  total_subjects_completed: number;
  total_subjects_remaining: number;
}

export function CurriculumProgressCard() {
  const { studentId, isLoaded: authLoaded } = useCurrentStudentId();
  const { data, error, loading } = useTandikan(
    () =>
      studentId ? api.get<CurriculumStatus>(`/ai/curriculum-status/${studentId}/`) : new Promise<CurriculumStatus>(() => {}),
    [studentId],
  );

  const isLoading = !authLoaded || loading;
  const total = data ? data.total_subjects_completed + data.total_subjects_remaining : 0;
  const pct = total > 0 && data ? Math.round((data.total_subjects_completed / total) * 100) : 0;

  return (
    <Card>
      <CardHeader>
        <CardTitle>
          <div className="flex size-7 items-center justify-center rounded-lg border bg-muted text-muted-foreground">
            <GraduationCap className="size-4" />
          </div>
        </CardTitle>
        <CardDescription>Curriculum Progress</CardDescription>
      </CardHeader>
      <CardContent className="flex flex-col gap-3">
        {isLoading && <Skeleton className="h-9 w-32" />}
        {!isLoading && Boolean(error) && <ApiFallback error={error} />}
        {!isLoading && !error && data && (
          <>
            <div className="flex items-baseline gap-2">
              <div className="font-medium text-2xl leading-none tracking-tight">{pct}%</div>
              <span className="text-muted-foreground text-sm">
                {data.total_subjects_completed} of {total} subjects
              </span>
            </div>
            <Progress value={pct} />
            <p className="text-muted-foreground text-sm">
              {data.total_units_completed} units completed · {data.curriculum}
            </p>
          </>
        )}
      </CardContent>
    </Card>
  );
}
