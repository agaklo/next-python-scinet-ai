import type { Metadata } from "next";
import Card from "@/components/Card";
import PageLayout from "@/components/PageLayout";
import { companyValues } from "@/models/about";

export const metadata: Metadata = {
  title: "O nas",
  description: "Poznaj nasz zespół i historię naszej firmy.",
};

export default function AboutPage() {
  return (
    <PageLayout title="O nas">
      <div className="flex flex-col gap-6 text-lg leading-8 text-zinc-600 dark:text-zinc-400">
        <p>
          Jesteśmy niewielkim, ale doświadczonym zespołem programistów,
          projektantów i pasjonatów nowych technologii. Od 2015 roku pomagamy
          firmom z całej Polski tworzyć nowoczesne aplikacje internetowe,
          które są szybkie, bezpieczne i przyjazne dla użytkowników.
        </p>
        <p>
          Naszą misją jest przekształcanie pomysłów w działające rozwiązania.
          Wierzymy, że dobra technologia powinna być prosta w obsłudze,
          a współpraca – przyjemna i przejrzysta na każdym etapie projektu.
        </p>
      </div>

      <section className="flex flex-col gap-6">
        <h2 className="text-2xl font-semibold tracking-tight text-black dark:text-zinc-50">
          Nasze wartości
        </h2>
        <div className="grid gap-4 sm:grid-cols-3">
          {companyValues.map(({ title, description }) => (
            <Card key={title}>
              <h3 className="mb-2 font-semibold text-black dark:text-zinc-50">
                {title}
              </h3>
              <p className="text-sm leading-6 text-zinc-600 dark:text-zinc-400">
                {description}
              </p>
            </Card>
          ))}
        </div>
      </section>
    </PageLayout>
  );
}
