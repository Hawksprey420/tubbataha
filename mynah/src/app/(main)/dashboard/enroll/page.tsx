import { EligibilityBanner } from "./_components/eligibility-banner";
import { EnrollPanel } from "./_components/enroll-panel";

export default function Page() {
  return (
    <div className="@container/main flex flex-col gap-4 md:gap-6">
      <EligibilityBanner />
      <EnrollPanel />
    </div>
  );
}
