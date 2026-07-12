"use client";

import { GraduationCap } from "lucide-react";

import { ApiFallback } from "@/components/tubbataha/api-fallback";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { useTandikan } from "@/hooks/use-tandikan";
import { api, type Paginated } from "@/lib/api";
import { useCurrentStudentId } from "@/lib/auth";

interface GradeEntry {
  id: number;
  student: number;
  grade_value: string | null;
}

interface GradeSheet {
  id: number;
  section: number;
  academic_year_term: number;
  is_submitted: boolean;
  entries: GradeEntry[];
}

interface StudentGradeRow {
  gradeSheetId: number;
  sectionId: number;
  termId: number;
  isSubmitted: boolean;
  gradeValue: string | null;
}

interface StudentRecord {
  id: number;
  student_id: string;
}

export function GradesTable() {
  const { studentId, isLoaded: authLoaded } = useCurrentStudentId();

  const { data: students, error: studentError, loading: studentLoading } = useTandikan(
    () =>
      studentId
        ? api.get<Paginated<StudentRecord>>("/students/", { search: studentId })
        : new Promise<Paginated<StudentRecord>>(() => {}),
    [studentId],
  );
  const studentPk = students?.results.find((s) => s.student_id === studentId)?.id;

  const { data, error, loading } = useTandikan(() => api.get<Paginated<GradeSheet>>("/grades/grade-sheets/"));

  const rows: StudentGradeRow[] =
    studentPk !== undefined && data
      ? data.results.flatMap((sheet) =>
          sheet.entries
            .filter((entry) => entry.student === studentPk)
            .map((entry) => ({
              gradeSheetId: sheet.id,
              sectionId: sheet.section,
              termId: sheet.academic_year_term,
              isSubmitted: sheet.is_submitted,
              gradeValue: entry.grade_value,
            })),
        )
      : [];

  const isLoading = !authLoaded || loading || studentLoading;
  const anyError = error ?? studentError;

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <GraduationCap className="size-4" />
          Grades
        </CardTitle>
        <CardDescription>Grade sheet entries for your sections, as encoded by faculty.</CardDescription>
      </CardHeader>
      <CardContent>
        {isLoading && (
          <div className="flex flex-col gap-2">
            <Skeleton className="h-8 w-full" />
            <Skeleton className="h-8 w-full" />
            <Skeleton className="h-8 w-full" />
          </div>
        )}
        {!isLoading && Boolean(anyError) && <ApiFallback error={anyError} />}
        {!isLoading && !anyError && (
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Section</TableHead>
                <TableHead>Term</TableHead>
                <TableHead>Status</TableHead>
                <TableHead className="text-right">Grade</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {rows.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={4} className="text-center text-muted-foreground">
                    No grades on file yet.
                  </TableCell>
                </TableRow>
              ) : (
                rows.map((row) => (
                  <TableRow key={row.gradeSheetId}>
                    <TableCell className="font-medium">#{row.sectionId}</TableCell>
                    <TableCell>#{row.termId}</TableCell>
                    <TableCell>
                      <Badge variant={row.isSubmitted ? "default" : "secondary"}>
                        {row.isSubmitted ? "Submitted" : "Pending"}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-right">{row.gradeValue ?? "—"}</TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        )}
      </CardContent>
    </Card>
  );
}
