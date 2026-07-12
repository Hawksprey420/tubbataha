import { AssessmentBreakdown } from "./_components/assessment-breakdown";
import { PaymentMethods } from "./_components/payment-methods";

export default function Page() {
  return (
    <div className="@container/main grid grid-cols-1 gap-4 md:gap-6 lg:grid-cols-2">
      <AssessmentBreakdown />
      <PaymentMethods />
    </div>
  );
}
