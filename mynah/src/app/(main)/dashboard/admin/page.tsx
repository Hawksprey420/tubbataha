import { AdminTabs } from "./_components/admin-tabs";

export default function Page() {
  return (
    <div className="@container/main flex flex-col gap-4 md:gap-6">
      <AdminTabs />
    </div>
  );
}
