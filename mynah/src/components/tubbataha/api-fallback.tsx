import { AlertCircle, WifiOff } from "lucide-react";

import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { isOffline } from "@/lib/api";

export function ApiFallback({ error }: { error: unknown }) {
  const offline = isOffline(error);
  const message = error instanceof Error ? error.message : "Unknown error";

  return (
    <Alert variant={offline ? "default" : "destructive"}>
      {offline ? <WifiOff /> : <AlertCircle />}
      <AlertTitle>{offline ? "Tandikan API is unreachable" : "Something went wrong"}</AlertTitle>
      <AlertDescription>
        {offline
          ? "Can't reach the Tandikan backend right now. Make sure it's running and NEXT_PUBLIC_TANDIKAN_API_URL is set correctly."
          : message}
      </AlertDescription>
    </Alert>
  );
}
