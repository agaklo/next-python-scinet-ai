import type { ImageLink, MediaType, Photo } from "./article";

type SizedImageLink = ImageLink & { width: number; height: number };

function hasSize(link: ImageLink): link is SizedImageLink {
  return link.width !== null && link.height !== null;
}

// Polymorphic base: each media type decides its label and which photos it shows.
abstract class MediaKind {
  abstract readonly label: string;

  photos(title: string, images: ImageLink[]): Photo[] {
    const largest = images
      .filter(hasSize)
      .reduce<SizedImageLink | null>(
        (best, link) => (best === null || link.width > best.width ? link : best),
        null,
      );
    if (largest === null) {
      return [];
    }
    return [
      {
        src: largest.href,
        width: largest.width,
        height: largest.height,
        alt: this.photoAlt(title),
      },
    ];
  }

  protected photoAlt(title: string): string {
    return title;
  }
}

class ImageKind extends MediaKind {
  readonly label = "Zdjęcie";
}

class VideoKind extends MediaKind {
  readonly label = "Film";

  protected photoAlt(title: string): string {
    return `Kadr z filmu: ${title}`;
  }
}

class AudioKind extends MediaKind {
  readonly label = "Nagranie";

  photos(): Photo[] {
    return [];
  }
}

const mediaKinds: Record<MediaType, MediaKind> = {
  image: new ImageKind(),
  video: new VideoKind(),
  audio: new AudioKind(),
};

export function mediaKindFor(mediaType: MediaType): MediaKind {
  return mediaKinds[mediaType];
}
