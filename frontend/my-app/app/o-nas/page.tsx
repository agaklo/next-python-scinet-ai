import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "O nas",
  description: "Poznaj nasz zespół i historię naszej firmy.",
};

const values = [
  {
    title: "Jakość",
    text: "Dbamy o każdy szczegół – od pierwszego szkicu po wdrożenie gotowego produktu.",
  },
  {
    title: "Zaufanie",
    text: "Stawiamy na otwartą komunikację i długotrwałe relacje z naszymi klientami.",
  },
  {
    title: "Rozwój",
    text: "Nieustannie się uczymy i śledzimy najnowsze trendy w świecie technologii.",
  },
];

export default function ONas() {
  return (
    <div className="flex flex-col flex-1 items-center bg-zinc-50 font-sans dark:bg-black">
      <main className="flex flex-1 w-full max-w-3xl flex-col gap-12 py-24 px-6 bg-white dark:bg-black sm:px-16">
        <div className="flex flex-col gap-6">
          <h1 className="text-3xl font-semibold leading-10 tracking-tight text-black dark:text-zinc-50">
            O nas
          </h1>
          <p className="text-lg leading-8 text-zinc-600 dark:text-zinc-400">
            Jesteśmy niewielkim, ale doświadczonym zespołem programistów,
            projektantów i pasjonatów nowych technologii. Od 2015 roku pomagamy
            firmom z całej Polski tworzyć nowoczesne aplikacje internetowe,
            które są szybkie, bezpieczne i przyjazne dla użytkowników.
          </p>
          <p className="text-lg leading-8 text-zinc-600 dark:text-zinc-400">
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
            {values.map(({ title, text }) => (
              <div
                key={title}
                className="rounded-2xl border border-black/[.08] p-5 dark:border-white/[.145]"
              >
                <h3 className="mb-2 font-semibold text-black dark:text-zinc-50">
                  {title}
                </h3>
                <p className="text-sm leading-6 text-zinc-600 dark:text-zinc-400">
                  {text}
                </p>
              </div>
            ))}
          </div>
        </section>
      </main>
    </div>
  );
}
