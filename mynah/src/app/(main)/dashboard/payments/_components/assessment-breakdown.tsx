"use client";

import { Receipt } from "lucide-react";

import { ApiFallback } from "@/components/tubbataha/api-fallback";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { useTandikan } from "@/hooks/use-tandikan";
import { api, type Paginated } from "@/lib/api";
import { useCurrentStudentId } from "@/lib/auth";
import { formatCurrency } from "@/lib/utils";

interface AssessmentLineItem {
  id: number;
  account: number | null;
  account_name: string;
  amount: string | number;
  description: string;
}

interface Assessment {
  id: number;
  student: number;
  academic_year_term: number;
  total_amount: string | number;
  is_finalized: boolean;
  line_items: AssessmentLineItem[];
}

interface StudentRecord {
  id: number;
  student_id: string;
}

export function AssessmentBreakdown() {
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

  const studentPk = students?.results.find((s) => s.student_id === studentId)?.id;

  const { data, error, loading } = useTandikan(
    () => api.get<Paginated<Assessment>>("/accounting/assessments/", { student: studentPk }),
    [studentPk],
  );

  const isLoading = !authLoaded || loading || studentLoading;
  const anyError = error ?? studentError;
  const assessment = data?.results[0];

  return (
    <Card>
      <CardHeader>
        <CardTitle>
          <div className="flex size-7 items-center justify-center rounded-lg border bg-muted text-muted-foreground">
            <Receipt className="size-4" />
          </div>
        </CardTitle>
        <CardDescription>Current Term Assessment</CardDescription>
      </CardHeader>
      <CardContent className="flex flex-col gap-4">
        {isLoading && <Skeleton className="h-40 w-full" />}
        {!isLoading && Boolean(anyError) && <ApiFallback error={anyError} />}
        {!isLoading && !anyError && studentPk !== undefined && !assessment && (
          <p className="text-muted-foreground text-sm">No assessment on file for the active term yet.</p>
        )}
        {!isLoading && !anyError && assessment && (
          <>
            <div className="flex flex-wrap items-center gap-2">
              <div className="font-medium text-2xl leading-none tracking-tight">
                {formatCurrency(Number(assessment.total_amount), { currency: "PHP", locale: "en-PH" })}
              </div>
              <Badge variant={assessment.is_finalized ? "default" : "secondary"}>
                {assessment.is_finalized ? "Finalized" : "Provisional"}
              </Badge>
            </div>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Item</TableHead>
                  <TableHead className="text-right">Amount</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {assessment.line_items.map((item) => (
                  <TableRow key={item.id}>
                    <TableCell>{item.description || item.account_name}</TableCell>
                    <TableCell className="text-right">
                      {formatCurrency(Number(item.amount), { currency: "PHP", locale: "en-PH" })}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </>
        )}
      </CardContent>
    </Card>
  );
}
