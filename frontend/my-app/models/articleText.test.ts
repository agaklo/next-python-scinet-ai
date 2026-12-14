import assert from "node:assert/strict";
import { describe, it } from "node:test";
import type { ArticleDetail } from "./article.ts";
import { articleDetails, formatDate } from "./articleText.ts";

const article: ArticleDetail = {
  id: 1,
  nasa_id: "PIA06909",
  title: "Kepler",
  media_type: "image",
  date_created: "2004-10-06T00:00:00Z",
  thumbnail: null,
  center: "JPL",
  description: "Opis",
  description_508: "Krótki opis",
  keywords: ["Supernova", "Kepler"],
  location: "Pasadena",
  photographer: "NASA",
  secondary_creator: "Hubble",
  album: ["Hubble", "Chandra"],
  images: [],
};

describe("formatDate", () => {
  it("formats an ISO date in Polish using UTC", () => {
    assert.equal(formatDate("2010-01-26T00:00:00Z"), "26 stycznia 2010");
    assert.equal(formatDate("2010-01-26T23:30:00Z"), "26 stycznia 2010");
  });
});

describe("articleDetails", () => {
  it("lists all filled fields with Polish labels", () => {
    assert.deepEqual(articleDetails(article), [
      { label: "Identyfikator NASA", value: "PIA06909" },
      { label: "Krótki opis", value: "Krótki opis" },
      { label: "Ośrodek NASA", value: "JPL" },
      { label: "Miejsce", value: "Pasadena" },
      { label: "Autor zdjęcia", value: "NASA" },
      { label: "Współtwórcy", value: "Hubble" },
      { label: "Albumy", value: "Hubble, Chandra" },
      { label: "Słowa kluczowe", value: "Supernova, Kepler" },
    ]);
  });

  it("skips empty fields", () => {
    const sparse: ArticleDetail = {
      ...article,
      description_508: null,
      center: null,
      location: null,
      photographer: null,
      secondary_creator: "",
      album: [],
      keywords: [],
    };

    assert.deepEqual(articleDetails(sparse), [
      { label: "Identyfikator NASA", value: "PIA06909" },
    ]);
  });
});
