import { CurriculumStatusView } from "./_components/curriculum-status";

export default function Page() {
  return (
    <div className="flex flex-col gap-4">
      <div className="space-y-1">
        <h1 className="text-3xl tracking-tight">Curriculum</h1>
        <p className="text-muted-foreground text-sm">Track your progress against your assigned curriculum.</p>
      </div>

      <CurriculumStatusView />
    </div>
  );
}
