import type { ArticleSummary } from "@/models/article";
import { formatDate } from "@/models/articleText";
import { mediaKindFor } from "@/models/mediaKind";

type ArticleMetaProps = {
  article: ArticleSummary;
};

export default function ArticleMeta({ article }: ArticleMetaProps) {
  return (
    <p className="text-sm font-medium text-zinc-500 dark:text-zinc-400">
      {mediaKindFor(article.media_type).label}
      {article.date_created && ` · ${formatDate(article.date_created)}`}
    </p>
  );
}
