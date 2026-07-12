"use client";

import { ListChecks } from "lucide-react";

import { ApiFallback } from "@/components/tubbataha/api-fallback";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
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
  remaining: CurriculumSubject[];
}

export function RemainingSubjectsTable() {
  const { studentId, isLoaded: authLoaded } = useCurrentStudentId();
  const { data, error, loading } = useTandikan(
    () =>
      studentId ? api.get<CurriculumStatus>(`/ai/curriculum-status/${studentId}/`) : new Promise<CurriculumStatus>(() => {}),
    [studentId],
  );
  const isLoading = !authLoaded || loading;

  return (
    <Card className="col-span-1 lg:col-span-2">
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <ListChecks className="size-4" />
          Remaining Subjects
        </CardTitle>
        <CardDescription>Subjects left to complete your curriculum</CardDescription>
      </CardHeader>
      <CardContent>
        {isLoading && (
          <div className="flex flex-col gap-2">
            <Skeleton className="h-8 w-full" />
            <Skeleton className="h-8 w-full" />
            <Skeleton className="h-8 w-full" />
          </div>
        )}
        {!isLoading && Boolean(error) && <ApiFallback error={error} />}
        {!isLoading && !error && data && (
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Code</TableHead>
                <TableHead>Title</TableHead>
                <TableHead className="text-right">Units</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {data.remaining.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={3} className="text-center text-muted-foreground">
                    No remaining subjects — curriculum complete.
                  </TableCell>
                </TableRow>
              ) : (
                data.remaining.slice(0, 8).map((subject) => (
                  <TableRow key={subject.subject_code}>
                    <TableCell className="font-medium">{subject.subject_code}</TableCell>
                    <TableCell>{subject.subject_title}</TableCell>
                    <TableCell className="text-right">{subject.units}</TableCell>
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
