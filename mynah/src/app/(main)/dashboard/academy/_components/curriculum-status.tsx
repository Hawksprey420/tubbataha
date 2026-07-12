"use client";

import { CheckCircle2, Circle } from "lucide-react";

import { ApiFallback } from "@/components/tubbataha/api-fallback";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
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
  student_id: string;
  curriculum: string;
  completed: CurriculumSubject[];
  remaining: CurriculumSubject[];
  total_units_completed: number;
  total_subjects_completed: number;
  total_subjects_remaining: number;
}

function groupByYearTerm(subjects: CurriculumSubject[]) {
  const groups = new Map<string, CurriculumSubject[]>();
  for (const subject of subjects) {
    const key = `Year ${subject.year_level} · Term ${subject.term}`;
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key)!.push(subject);
  }
  return Array.from(groups.entries()).sort(([a], [b]) => a.localeCompare(b));
}

export function CurriculumStatusView() {
  const { studentId, isLoaded: authLoaded } = useCurrentStudentId();
  const { data, error, loading } = useTandikan(
    () =>
      studentId ? api.get<CurriculumStatus>(`/ai/curriculum-status/${studentId}/`) : new Promise<CurriculumStatus>(() => {}),
    [studentId],
  );

  if (!authLoaded || loading) {
    return (
      <div className="flex flex-col gap-4">
        <Skeleton className="h-24 w-full" />
        <Skeleton className="h-64 w-full" />
      </div>
    );
  }
  if (error) return <ApiFallback error={error} />;
  if (!data) return null;

  const total = data.total_subjects_completed + data.total_subjects_remaining;
  const pct = total > 0 ? Math.round((data.total_subjects_completed / total) * 100) : 0;
  const remainingByTerm = groupByYearTerm(data.remaining);
  const completedByTerm = groupByYearTerm(data.completed);

  return (
    <div className="flex flex-col gap-4 md:gap-6">
      <Card>
        <CardHeader>
          <CardTitle>{data.curriculum}</CardTitle>
          <CardDescription>
            {data.total_subjects_completed} of {total} subjects completed · {data.total_units_completed} units
          </CardDescription>
        </CardHeader>
        <CardContent>
          <Progress value={pct} />
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Circle className="size-4" />
            Remaining Subjects
          </CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          {remainingByTerm.length === 0 ? (
            <p className="text-muted-foreground text-sm">No remaining subjects — curriculum complete.</p>
          ) : (
            remainingByTerm.map(([term, subjects]) => (
              <div key={term} className="flex flex-col gap-2">
                <Badge variant="secondary" className="w-fit">
                  {term}
                </Badge>
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Code</TableHead>
                      <TableHead>Title</TableHead>
                      <TableHead className="text-right">Units</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {subjects.map((subject) => (
                      <TableRow key={subject.subject_code}>
                        <TableCell className="font-medium">{subject.subject_code}</TableCell>
                        <TableCell>{subject.subject_title}</TableCell>
                        <TableCell className="text-right">{subject.units}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            ))
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <CheckCircle2 className="size-4" />
            Completed Subjects
          </CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          {completedByTerm.length === 0 ? (
            <p className="text-muted-foreground text-sm">No subjects completed yet.</p>
          ) : (
            completedByTerm.map(([term, subjects]) => (
              <div key={term} className="flex flex-col gap-2">
                <Badge variant="default" className="w-fit">
                  {term}
                </Badge>
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Code</TableHead>
                      <TableHead>Title</TableHead>
                      <TableHead className="text-right">Units</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {subjects.map((subject) => (
                      <TableRow key={subject.subject_code}>
                        <TableCell className="font-medium">{subject.subject_code}</TableCell>
                        <TableCell>{subject.subject_title}</TableCell>
                        <TableCell className="text-right">{subject.units}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            ))
          )}
        </CardContent>
      </Card>
    </div>
  );
}
