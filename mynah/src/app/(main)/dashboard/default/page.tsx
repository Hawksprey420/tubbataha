import { BalanceCard } from "./_components/balance-card";
import { CurriculumProgressCard } from "./_components/curriculum-progress-card";
import { EnrollmentPeriodCard } from "./_components/enrollment-period-card";
import { RemainingSubjectsTable } from "./_components/remaining-subjects-table";

export default function Page() {
  return (
    <div className="@container/main flex flex-col gap-4 md:gap-6">
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 md:gap-6 lg:grid-cols-3">
        <EnrollmentPeriodCard />
        <BalanceCard />
        <CurriculumProgressCard />
      </div>
      <div className="grid grid-cols-1 gap-4 md:gap-6 lg:grid-cols-2">
        <RemainingSubjectsTable />
      </div>
    </div>
  );
}
