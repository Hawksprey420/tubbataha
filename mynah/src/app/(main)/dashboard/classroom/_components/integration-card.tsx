import { type LucideIcon } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

interface IntegrationCardProps {
  icon: LucideIcon;
  name: string;
  description: string;
  envHint: string;
  items: string[];
}

export function IntegrationCard({ icon: Icon, name, description, envHint, items }: IntegrationCardProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>
          <div className="flex size-7 items-center justify-center rounded-lg border bg-muted text-muted-foreground">
            <Icon className="size-4" />
          </div>
        </CardTitle>
        <CardDescription>{name}</CardDescription>
      </CardHeader>
      <CardContent className="flex flex-col gap-3">
        <div className="flex items-center gap-2">
          <Badge variant="secondary">Not connected</Badge>
        </div>
        <p className="text-muted-foreground text-sm">{description}</p>
        <ul className="text-muted-foreground list-inside list-disc text-sm">
          {items.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
        <p className="text-muted-foreground text-xs">Set {envHint} to enable this integration.</p>
      </CardContent>
    </Card>
  );
}
