import { MynahChat } from "./_components/mynah-chat";

export default function Page() {
  return (
    <div className="flex h-full min-h-0 flex-col gap-2">
      <div className="flex flex-col gap-0.5">
        <h1 className="font-medium text-sm leading-none">Mynah Chat</h1>
        <p className="text-muted-foreground text-sm">
          Ask about enrollment, balance, curriculum, grades, or classroom updates.
        </p>
      </div>
      <MynahChat />
    </div>
  );
}
