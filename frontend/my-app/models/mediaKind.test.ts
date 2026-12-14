import assert from "node:assert/strict";
import { describe, it } from "node:test";
import type { ImageLink } from "./article.ts";
import { mediaKindFor } from "./mediaKind.ts";

const thumb: ImageLink = {
  href: "https://images-assets.nasa.gov/image/A/A~thumb.jpg",
  rel: "preview",
  render: "image",
  width: 300,
  height: 168,
  size: 6100,
};

const large: ImageLink = {
  href: "https://images-assets.nasa.gov/image/A/A~large.jpg",
  rel: "alternate",
  render: "image",
  width: 800,
  height: 450,
  size: 18000,
};

const withoutSize: ImageLink = {
  href: "https://images-assets.nasa.gov/image/A/A~orig.jpg",
  rel: "canonical",
  render: "image",
  width: null,
  height: null,
  size: null,
};

describe("mediaKindFor", () => {
  it("gives every media type its own Polish label", () => {
    assert.equal(mediaKindFor("image").label, "Zdjęcie");
    assert.equal(mediaKindFor("video").label, "Film");
    assert.equal(mediaKindFor("audio").label, "Nagranie");
  });

  it("returns the largest sized rendition as the photo of an image", () => {
    const photos = mediaKindFor("image").photos("Supernowa", [
      thumb,
      large,
      withoutSize,
    ]);

    assert.deepEqual(photos, [
      { src: large.href, width: 800, height: 450, alt: "Supernowa" },
    ]);
  });

  it("keeps the first rendition when sizes are equal", () => {
    const sameWidth = { ...large, href: "https://images-assets.nasa.gov/b" };

    const photos = mediaKindFor("image").photos("T", [large, sameWidth]);

    assert.equal(photos[0].src, large.href);
  });

  it("describes a video photo as a frame of the film", () => {
    const photos = mediaKindFor("video").photos("Wybuch", [thumb]);

    assert.deepEqual(photos, [
      {
        src: thumb.href,
        width: 300,
        height: 168,
        alt: "Kadr z filmu: Wybuch",
      },
    ]);
  });

  it("returns no photos for audio", () => {
    assert.deepEqual(mediaKindFor("audio").photos("Dźwięk", [large]), []);
  });

  it("returns no photos when no rendition has a size", () => {
    assert.deepEqual(mediaKindFor("image").photos("T", [withoutSize]), []);
    assert.deepEqual(mediaKindFor("image").photos("T", []), []);
  });

  it("ignores renditions with only one dimension", () => {
    const onlyWidth = { ...large, height: null };
    const onlyHeight = { ...large, width: null };

    assert.deepEqual(
      mediaKindFor("image").photos("T", [onlyWidth, onlyHeight]),
      [],
    );
  });
});
