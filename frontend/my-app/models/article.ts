export type MediaType = "image" | "video" | "audio";

export type ImageLink = {
  href: string;
  rel: string;
  render: string | null;
  width: number | null;
  height: number | null;
  size: number | null;
};

export type ArticleSummary = {
  id: number;
  nasa_id: string;
  title: string;
  media_type: MediaType;
  date_created: string | null;
  thumbnail: string | null;
};

export type ArticleDetail = ArticleSummary & {
  center: string | null;
  description: string | null;
  description_508: string | null;
  keywords: string[];
  location: string | null;
  photographer: string | null;
  secondary_creator: string | null;
  album: string[];
  images: ImageLink[];
};

export type Photo = {
  src: string;
  width: number;
  height: number;
  alt: string;
};
