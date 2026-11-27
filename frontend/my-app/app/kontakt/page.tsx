import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Kontakt",
  description: "Skontaktuj się z nami – chętnie odpowiemy na Twoje pytania.",
};

const contactDetails = [
  { label: "Adres", value: "ul. Przykładowa 12, 00-001 Warszawa" },
  { label: "Telefon", value: "+48 123 456 789" },
  { label: "E-mail", value: "kontakt@przyklad.pl" },
  { label: "Godziny pracy", value: "Pon.–Pt., 9:00–17:00" },
];

export default function Kontakt() {
  return (
    <div className="flex flex-col flex-1 items-center bg-zinc-50 font-sans dark:bg-black">
      <main className="flex flex-1 w-full max-w-3xl flex-col gap-12 py-24 px-6 bg-white dark:bg-black sm:px-16">
        <div className="flex flex-col gap-6">
          <h1 className="text-3xl font-semibold leading-10 tracking-tight text-black dark:text-zinc-50">
            Kontakt
          </h1>
          <p className="text-lg leading-8 text-zinc-600 dark:text-zinc-400">
            Masz pytanie, pomysł na projekt lub chcesz nawiązać współpracę?
            Napisz do nas lub zadzwoń – odpowiadamy zazwyczaj w ciągu jednego
            dnia roboczego.
          </p>
        </div>

        <dl className="grid gap-4 sm:grid-cols-2">
          {contactDetails.map(({ label, value }) => (
            <div
              key={label}
              className="rounded-2xl border border-black/[.08] p-5 dark:border-white/[.145]"
            >
              <dt className="mb-1 text-sm font-medium text-zinc-500 dark:text-zinc-400">
                {label}
              </dt>
              <dd className="font-semibold text-black dark:text-zinc-50">
                {value}
              </dd>
            </div>
          ))}
        </dl>

        <div className="flex flex-col gap-4 text-base font-medium sm:flex-row">
          <a
            href="mailto:kontakt@przyklad.pl"
            className="flex h-12 w-full items-center justify-center rounded-full bg-foreground px-5 text-background transition-colors hover:bg-[#383838] dark:hover:bg-[#ccc] sm:w-auto"
          >
            Napisz wiadomość
          </a>
          <a
            href="tel:+48123456789"
            className="flex h-12 w-full items-center justify-center rounded-full border border-solid border-black/[.08] px-5 transition-colors hover:border-transparent hover:bg-black/[.04] dark:border-white/[.145] dark:hover:bg-[#1a1a1a] sm:w-auto"
          >
            Zadzwoń do nas
          </a>
        </div>
      </main>
    </div>
  );
}
