import type { Detail } from "./detail";

export const contactEmail = "kontakt@przyklad.pl";
export const contactPhone = "+48 123 456 789";

export const contactDetails: Detail[] = [
  { label: "Adres", value: "ul. Przykładowa 12, 00-001 Warszawa" },
  { label: "Telefon", value: contactPhone },
  { label: "E-mail", value: contactEmail },
  { label: "Godziny pracy", value: "Pon.–Pt., 9:00–17:00" },
];
