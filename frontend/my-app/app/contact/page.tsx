import type { Metadata } from "next";
import ButtonLink from "@/components/ButtonLink";
import DetailList from "@/components/DetailList";
import PageLayout from "@/components/PageLayout";
import { contactDetails, contactEmail, contactPhone } from "@/models/contact";

export const metadata: Metadata = {
  title: "Kontakt",
  description: "Skontaktuj się z nami – chętnie odpowiemy na Twoje pytania.",
};

export default function ContactPage() {
  return (
    <PageLayout title="Kontakt">
      <p className="text-lg leading-8 text-zinc-600 dark:text-zinc-400">
        Masz pytanie, pomysł na projekt lub chcesz nawiązać współpracę?
        Napisz do nas lub zadzwoń – odpowiadamy zazwyczaj w ciągu jednego dnia
        roboczego.
      </p>

      <DetailList details={contactDetails} />

      <div className="flex flex-col gap-4 text-base font-medium sm:flex-row">
        <ButtonLink
          variant="primary"
          href={`mailto:${contactEmail}`}
          className="sm:w-auto"
        >
          Napisz wiadomość
        </ButtonLink>
        <ButtonLink
          variant="secondary"
          href={`tel:${contactPhone.replaceAll(" ", "")}`}
          className="sm:w-auto"
        >
          Zadzwoń do nas
        </ButtonLink>
      </div>
    </PageLayout>
  );
}
