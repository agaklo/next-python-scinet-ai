import ArticleCard from "@/components/ArticleCard";
import { ArticlesApi } from "@/models/articlesApi";

export default async function ArticleList() {
  const articles = await ArticlesApi.getInstance().list();

  return (
    <div className="grid gap-4 sm:grid-cols-2">
      {articles.map((article) => (
        <ArticleCard key={article.id} article={article} />
      ))}
    </div>
  );
}
