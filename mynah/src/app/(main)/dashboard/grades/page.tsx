import { GradesTable } from "./_components/grades-table";

export default function Page() {
  return (
    <div className="@container/main flex flex-col gap-4 md:gap-6">
      <GradesTable />
    </div>
  );
}
