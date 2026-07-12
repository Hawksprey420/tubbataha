"use client";

import { ApiFallback } from "@/components/tubbataha/api-fallback";
import { Checkbox } from "@/components/ui/checkbox";
import { Skeleton } from "@/components/ui/skeleton";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { useTandikan } from "@/hooks/use-tandikan";
import { api, type Paginated } from "@/lib/api";

export interface ClassSection {
  id: number;
  section_code: string;
  subject_code: string;
  subject_title: string;
  section_type: string;
  faculty_name: string | null;
  schedule_day: string;
  schedule_time_start: string | null;
  schedule_time_end: string | null;
  current_enrollment_count: number;
}

export function SectionPicker({
  selected,
  onToggle,
}: {
  selected: number[];
  onToggle: (sectionId: number) => void;
}) {
  const { data, error, loading } = useTandikan(() => api.get<Paginated<ClassSection>>("/sections/"));

  if (loading) {
    return (
      <div className="flex flex-col gap-2">
        <Skeleton className="h-8 w-full" />
        <Skeleton className="h-8 w-full" />
        <Skeleton className="h-8 w-full" />
      </div>
    );
  }
  if (error) return <ApiFallback error={error} />;
  if (!data || data.results.length === 0) {
    return <p className="text-muted-foreground text-sm">No sections offered this term.</p>;
  }

  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead className="w-10" />
          <TableHead>Section</TableHead>
          <TableHead>Subject</TableHead>
          <TableHead>Faculty</TableHead>
          <TableHead>Schedule</TableHead>
          <TableHead className="text-right">Slots</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {data.results.map((section) => (
          <TableRow key={section.id}>
            <TableCell>
              <Checkbox
                checked={selected.includes(section.id)}
                onCheckedChange={() => onToggle(section.id)}
              />
            </TableCell>
            <TableCell className="font-medium">{section.section_code}</TableCell>
            <TableCell>
              {section.subject_code} — {section.subject_title}
            </TableCell>
            <TableCell>{section.faculty_name ?? "TBA"}</TableCell>
            <TableCell>
              {section.schedule_day
                ? `${section.schedule_day} ${section.schedule_time_start ?? ""}-${section.schedule_time_end ?? ""}`
                : "TBA"}
            </TableCell>
            <TableCell className="text-right">{section.current_enrollment_count}</TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}
