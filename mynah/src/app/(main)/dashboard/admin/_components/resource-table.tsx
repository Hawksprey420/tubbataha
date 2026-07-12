"use client";

import { ApiFallback } from "@/components/tubbataha/api-fallback";
import { Skeleton } from "@/components/ui/skeleton";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { useTandikan } from "@/hooks/use-tandikan";
import { api, type Paginated } from "@/lib/api";

export interface ResourceColumn<T> {
  header: string;
  cell: (row: T) => React.ReactNode;
  className?: string;
}

interface ResourceTableProps<T extends { id: number }> {
  endpoint: string;
  columns: ResourceColumn<T>[];
  emptyMessage?: string;
}

export function ResourceTable<T extends { id: number }>({
  endpoint,
  columns,
  emptyMessage = "No records found.",
}: ResourceTableProps<T>) {
  const { data, error, loading } = useTandikan(() => api.get<Paginated<T>>(endpoint), [endpoint]);

  return (
    <div className="flex flex-col gap-3">
      {loading && <Skeleton className="h-64 w-full" />}
      {!loading && Boolean(error) && <ApiFallback error={error} />}
      {!loading && !error && data && data.results.length === 0 && (
        <p className="text-muted-foreground text-sm">{emptyMessage}</p>
      )}
      {!loading && !error && data && data.results.length > 0 && (
        <>
          <Table>
            <TableHeader>
              <TableRow>
                {columns.map((column) => (
                  <TableHead key={column.header} className={column.className}>
                    {column.header}
                  </TableHead>
                ))}
              </TableRow>
            </TableHeader>
            <TableBody>
              {data.results.map((row) => (
                <TableRow key={row.id}>
                  {columns.map((column) => (
                    <TableCell key={column.header} className={column.className}>
                      {column.cell(row)}
                    </TableCell>
                  ))}
                </TableRow>
              ))}
            </TableBody>
          </Table>
          <p className="text-muted-foreground text-xs">
            Showing {data.results.length} of {data.count} record{data.count === 1 ? "" : "s"}.
          </p>
        </>
      )}
    </div>
  );
}
