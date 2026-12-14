import Card from "@/components/Card";
import type { Detail } from "@/models/detail";

type DetailListProps = {
  details: Detail[];
};

export default function DetailList({ details }: DetailListProps) {
  return (
    <dl className="grid gap-4 sm:grid-cols-2">
      {details.map(({ label, value }) => (
        <Card key={label}>
          <dt className="mb-1 text-sm font-medium text-zinc-500 dark:text-zinc-400">
            {label}
          </dt>
          <dd className="font-semibold text-black dark:text-zinc-50">
            {value}
          </dd>
        </Card>
      ))}
    </dl>
  );
}
