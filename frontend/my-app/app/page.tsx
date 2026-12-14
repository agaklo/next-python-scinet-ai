import { Suspense } from "react";
import ArticleList from "@/components/ArticleList";
import LoadingMessage from "@/components/LoadingMessage";
import PageLayout from "@/components/PageLayout";

export default function Home() {
  return (
    <PageLayout title="Artykuły NASA">
      <Suspense fallback={<LoadingMessage />}>
        <ArticleList />
      </Suspense>
    </PageLayout>
  );
}
