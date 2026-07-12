"use client";

import { CalendarClock } from "lucide-react";

import { ApiFallback } from "@/components/tubbataha/api-fallback";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useTandikan } from "@/hooks/use-tandikan";
import { api } from "@/lib/api";

interface EnrollmentPeriod {
  academic_year: string;
  term: string;
  current_state: string;
  today: string;
  start_date?: string;
  end_date?: string;
  late_enrollment_date?: string;
}

const STATE_LABEL: Record<string, string> = {
  ENROLLMENT_OPEN: "Enrollment Open",
  ENROLLMENT_OPEN_LATE: "Late Enrollment",
  ADD_CHANGE_OPEN: "Add/Change Open",
  DROP_OPEN: "Drop Open",
  GRADE_ENCODING_OPEN: "Grade Encoding",
  CLOSED: "Closed",
  INACTIVE: "Inactive",
};

export function EnrollmentPeriodCard() {
  const { data, error, loading } = useTandikan(() => api.get<EnrollmentPeriod>("/ai/enrollment-period/active/"));

  return (
    <Card>
      <CardHeader>
        <CardTitle>
          <div className="flex size-7 items-center justify-center rounded-lg border bg-muted text-muted-foreground">
            <CalendarClock className="size-4" />
          </div>
        </CardTitle>
        <CardDescription>Enrollment Period</CardDescription>
      </CardHeader>
      <CardContent className="flex flex-col gap-2">
        {loading && <Skeleton className="h-9 w-32" />}
        {!loading && Boolean(error) && <ApiFallback error={error} />}
        {!loading && !error && data && (
          <>
            <div className="flex flex-wrap items-center gap-2">
              <div className="font-medium text-2xl leading-none tracking-tight">
                {data.academic_year} — {data.term}
              </div>
              <Badge variant={data.current_state.includes("OPEN") ? "default" : "secondary"}>
                {STATE_LABEL[data.current_state] ?? data.current_state}
              </Badge>
            </div>
            {data.end_date && <p className="text-muted-foreground text-sm">Ends {data.end_date}</p>}
          </>
        )}
      </CardContent>
    </Card>
  );
}
