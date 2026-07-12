import Link from "next/link";

import { CalendarCheck, GraduationCap, MessageSquare, Receipt, Waves } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { APP_CONFIG } from "@/config/app-config";

const FEATURES = [
  {
    icon: MessageSquare,
    title: "Mynah Chat",
    description: "Ask about enrollment, grades, or balances in plain language and get answers grounded in live data.",
  },
  {
    icon: CalendarCheck,
    title: "Enrollment",
    description: "Check eligibility, browse open sections, and enroll — validated against the same rules the registrar uses.",
  },
  {
    icon: GraduationCap,
    title: "Curriculum & Grades",
    description: "Track completed and remaining subjects against your curriculum, and view grade sheets as they're released.",
  },
  {
    icon: Receipt,
    title: "Payments",
    description: "See your assessment breakdown and settle your balance through the Cashier's Office or online gateways.",
  },
];

export default function Home() {
  return (
    <div className="flex min-h-dvh flex-col">
      <header className="flex items-center justify-between px-6 py-4 lg:px-12">
        <div className="flex items-center gap-2">
          <div className="flex size-8 items-center justify-center rounded-lg bg-primary text-primary-foreground">
            <Waves className="size-4" />
          </div>
          <span className="font-medium tracking-tight">{APP_CONFIG.name}</span>
        </div>
        <div className="flex items-center gap-2">
          <Button asChild variant="ghost">
            <Link href="/sign-in">Log in</Link>
          </Button>
          <Button asChild>
            <Link href="/dashboard/default">Open dashboard</Link>
          </Button>
        </div>
      </header>

      <main className="flex flex-1 flex-col items-center gap-16 px-6 py-16 text-center lg:px-12">
        <div className="flex max-w-2xl flex-col items-center gap-6">
          <Badge variant="secondary">Palawan State University</Badge>
          <h1 className="text-balance font-light text-4xl tracking-tight lg:text-6xl">
            The integrated academic portal for Project Tubbataha
          </h1>
          <p className="text-balance text-muted-foreground text-lg">
            Mynah brings enrollment, curriculum, grades, and payments together in one agentic student portal,
            wired directly to Tandikan — PSU&apos;s student information system.
          </p>
          <div className="flex flex-wrap items-center justify-center gap-3">
            <Button asChild size="lg">
              <Link href="/dashboard/default">Get started</Link>
            </Button>
            <Button asChild size="lg" variant="outline">
              <Link href="/dashboard/chat">Talk to Mynah</Link>
            </Button>
          </div>
        </div>

        <div className="grid w-full max-w-5xl grid-cols-1 gap-4 text-left sm:grid-cols-2 lg:grid-cols-4">
          {FEATURES.map((feature) => (
            <Card key={feature.title}>
              <CardHeader>
                <CardTitle>
                  <div className="flex size-7 items-center justify-center rounded-lg border bg-muted text-muted-foreground">
                    <feature.icon className="size-4" />
                  </div>
                </CardTitle>
                <CardDescription className="font-medium text-foreground">{feature.title}</CardDescription>
              </CardHeader>
              <CardContent>
                <p className="text-muted-foreground text-sm">{feature.description}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </main>

      <footer className="px-6 py-8 text-center text-muted-foreground text-xs lg:px-12">
        {APP_CONFIG.copyright}
      </footer>
    </div>
  );
}
