"use client";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";

import { ResourceTable } from "./resource-table";

interface College {
  id: number;
  college_code: string;
  college_name: string;
  college_dean: string;
}

interface AcademicProgram {
  id: number;
  program_code: string;
  program_name: string;
  college_name: string;
  no_of_years: number;
}

interface Subject {
  id: number;
  subject_code: string;
  subject_title: string;
  academic_units: string | number;
  is_ge: boolean;
  is_major: boolean;
}

interface Student {
  id: number;
  student_id: string;
  first_name: string;
  last_name: string;
  program_code: string | null;
  year_level: number;
  status: string;
}

export function AdminTabs() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Institution Records</CardTitle>
        <CardDescription>Read-only browse of core Tandikan reference data.</CardDescription>
      </CardHeader>
      <CardContent>
        <Tabs defaultValue="students">
          <TabsList>
            <TabsTrigger value="students">Students</TabsTrigger>
            <TabsTrigger value="colleges">Colleges</TabsTrigger>
            <TabsTrigger value="programs">Academic Programs</TabsTrigger>
            <TabsTrigger value="subjects">Subjects</TabsTrigger>
          </TabsList>
          <TabsContent value="students">
            <ResourceTable<Student>
              endpoint="/students/"
              emptyMessage="No students found."
              columns={[
                { header: "Student ID", cell: (row) => row.student_id },
                { header: "Name", cell: (row) => `${row.last_name}, ${row.first_name}` },
                { header: "Program", cell: (row) => row.program_code ?? "—" },
                { header: "Year", cell: (row) => row.year_level },
                { header: "Status", cell: (row) => <Badge variant="secondary">{row.status}</Badge> },
              ]}
            />
          </TabsContent>
          <TabsContent value="colleges">
            <ResourceTable<College>
              endpoint="/colleges/"
              emptyMessage="No colleges found."
              columns={[
                { header: "Code", cell: (row) => row.college_code },
                { header: "Name", cell: (row) => row.college_name },
                { header: "Dean", cell: (row) => row.college_dean || "—" },
              ]}
            />
          </TabsContent>
          <TabsContent value="programs">
            <ResourceTable<AcademicProgram>
              endpoint="/academic-programs/"
              emptyMessage="No academic programs found."
              columns={[
                { header: "Code", cell: (row) => row.program_code },
                { header: "Name", cell: (row) => row.program_name },
                { header: "College", cell: (row) => row.college_name },
                { header: "Years", cell: (row) => row.no_of_years },
              ]}
            />
          </TabsContent>
          <TabsContent value="subjects">
            <ResourceTable<Subject>
              endpoint="/subjects/"
              emptyMessage="No subjects found."
              columns={[
                { header: "Code", cell: (row) => row.subject_code },
                { header: "Title", cell: (row) => row.subject_title },
                { header: "Units", cell: (row) => row.academic_units },
                {
                  header: "Type",
                  cell: (row) => (
                    <div className="flex gap-1">
                      {row.is_ge && <Badge variant="secondary">GE</Badge>}
                      {row.is_major && <Badge variant="secondary">Major</Badge>}
                    </div>
                  ),
                },
              ]}
            />
          </TabsContent>
        </Tabs>
      </CardContent>
    </Card>
  );
}
