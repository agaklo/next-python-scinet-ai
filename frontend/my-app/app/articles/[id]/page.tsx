import { notFound } from "next/navigation";
import ArticleMeta from "@/components/ArticleMeta";
import BackLink from "@/components/BackLink";
import DetailList from "@/components/DetailList";
import PageLayout from "@/components/PageLayout";
import PhotoGallery from "@/components/PhotoGallery";
import { articleDetails } from "@/models/articleText";
import { ArticlesApi } from "@/models/articlesApi";
import { mediaKindFor } from "@/models/mediaKind";

export default async function ArticlePage({
  params,
}: PageProps<"/articles/[id]">) {
  const { id } = await params;
  const article = await ArticlesApi.getInstance().get(id);
  if (article === null) {
    notFound();
  }

  return (
    <PageLayout title={article.title}>
      <ArticleMeta article={article} />
      <PhotoGallery
        photos={mediaKindFor(article.media_type).photos(
          article.title,
          article.images,
        )}
      />
      {article.description && (
        <p className="whitespace-pre-line text-lg leading-8 text-zinc-600 dark:text-zinc-400">
          {article.description}
        </p>
      )}
      <DetailList details={articleDetails(article)} />
      <BackLink />
    </PageLayout>
  );
}
