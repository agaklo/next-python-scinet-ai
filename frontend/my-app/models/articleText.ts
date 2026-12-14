import type { ArticleDetail } from "./article";
import type { Detail } from "./detail";

const dateFormat = new Intl.DateTimeFormat("pl-PL", {
  day: "numeric",
  month: "long",
  year: "numeric",
  timeZone: "UTC",
});

export function formatDate(isoDate: string): string {
  return dateFormat.format(new Date(isoDate));
}

export function articleDetails(article: ArticleDetail): Detail[] {
  const details: [string, string | null][] = [
    ["Identyfikator NASA", article.nasa_id],
    ["Krótki opis", article.description_508],
    ["Ośrodek NASA", article.center],
    ["Miejsce", article.location],
    ["Autor zdjęcia", article.photographer],
    ["Współtwórcy", article.secondary_creator],
    ["Albumy", article.album.join(", ")],
    ["Słowa kluczowe", article.keywords.join(", ")],
  ];
  return details
    .filter((detail): detail is [string, string] => Boolean(detail[1]))
    .map(([label, value]) => ({ label, value }));
}
