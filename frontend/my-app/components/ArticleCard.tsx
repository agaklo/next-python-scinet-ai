import Image from "next/image";
import Link from "next/link";
import ArticleMeta from "@/components/ArticleMeta";
import Card from "@/components/Card";
import type { ArticleSummary } from "@/models/article";

type ArticleCardProps = {
  article: ArticleSummary;
};

export default function ArticleCard({ article }: ArticleCardProps) {
  return (
    <Card as="article">
      <div className="relative mb-4 flex aspect-video items-center justify-center overflow-hidden rounded-xl bg-zinc-100 text-sm text-zinc-500 dark:bg-zinc-900 dark:text-zinc-400">
        {article.thumbnail ? (
          <Image
            src={article.thumbnail}
            alt=""
            fill
            sizes="(min-width: 640px) 320px, 100vw"
            className="object-cover"
          />
        ) : (
          "Brak zdjęcia"
        )}
      </div>
      <ArticleMeta article={article} />
      <h2 className="mt-1 font-semibold text-black dark:text-zinc-50">
        <Link href={`/articles/${article.id}`} className="hover:underline">
          {article.title}
        </Link>
      </h2>
    </Card>
  );
}
