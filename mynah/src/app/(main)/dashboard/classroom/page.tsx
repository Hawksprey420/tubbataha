import Link from "next/link";

import { GraduationCap, School } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import * as googleClassroom from "@/lib/tools/google-classroom";

import { IntegrationCard } from "./_components/integration-card";

interface ClassroomCourse {
  id: string;
  name: string;
  section?: string;
  descriptionHeading?: string;
  alternateLink?: string;
}

async function getClassroomCourses(): Promise<{ courses: ClassroomCourse[] } | { error: string }> {
  try {
    const result = (await googleClassroom.execute("getCourses", {})) as { courses: ClassroomCourse[] };
    return result;
  } catch (error) {
    return { error: error instanceof Error ? error.message : "Unknown error" };
  }
}

function GoogleClassroomCard({ data }: { data: Awaited<ReturnType<typeof getClassroomCourses>> }) {
  if ("error" in data) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>
            <div className="flex size-7 items-center justify-center rounded-lg border bg-muted text-muted-foreground">
              <School className="size-4" />
            </div>
          </CardTitle>
          <CardDescription>Google Classroom</CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-3">
          <div className="flex items-center gap-2">
            <Badge variant="secondary">Not connected</Badge>
          </div>
          <p className="text-muted-foreground text-sm">{data.error}</p>
          <Button asChild size="sm" className="w-fit">
            <Link href="/dashboard/account">Connect Google Classroom</Link>
          </Button>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>
          <div className="flex size-7 items-center justify-center rounded-lg border bg-muted text-muted-foreground">
            <School className="size-4" />
          </div>
        </CardTitle>
        <CardDescription>Google Classroom</CardDescription>
      </CardHeader>
      <CardContent className="flex flex-col gap-3">
        <div className="flex items-center gap-2">
          <Badge>Connected</Badge>
        </div>
        {data.courses.length === 0 ? (
          <p className="text-muted-foreground text-sm">No active courses found.</p>
        ) : (
          <ul className="flex flex-col gap-2 text-sm">
            {data.courses.map((course) => (
              <li key={course.id} className="flex flex-col rounded-md border p-2">
                <span className="font-medium">{course.name}</span>
                {course.section && <span className="text-muted-foreground text-xs">{course.section}</span>}
                {course.alternateLink && (
                  <a
                    href={course.alternateLink}
                    target="_blank"
                    rel="noreferrer"
                    className="text-primary text-xs hover:underline"
                  >
                    Open in Classroom
                  </a>
                )}
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  );
}

export default async function Page() {
  const classroomData = await getClassroomCourses();

  return (
    <div className="@container/main grid grid-cols-1 gap-4 md:gap-6 lg:grid-cols-2">
      <GoogleClassroomCard data={classroomData} />
      <IntegrationCard
        icon={GraduationCap}
        name="Canvas LMS"
        description="Courses, assignments, and submissions will appear here once connected."
        envHint="CANVAS_BASE_URL / CANVAS_API_TOKEN"
        items={["Courses", "Assignments", "Submissions"]}
      />
    </div>
  );
}
