import type { ArticleDetail, ArticleSummary } from "./article";

const API_URL = "http://127.0.0.1:8000";

// Backend answers 404 for an unknown id and 422 for an id that is not a number.
const MISSING_ARTICLE_STATUSES = [404, 422];

// Singleton client of the FastAPI backend.
export class ArticlesApi {
  private static instance: ArticlesApi | null = null;

  static getInstance(): ArticlesApi {
    ArticlesApi.instance ??= new ArticlesApi();
    return ArticlesApi.instance;
  }

  async list(): Promise<ArticleSummary[]> {
    const response = await this.request("/");
    return this.parse(response);
  }

  async get(id: string): Promise<ArticleDetail | null> {
    const response = await this.request(`/items/${encodeURIComponent(id)}`);
    if (MISSING_ARTICLE_STATUSES.includes(response.status)) {
      return null;
    }
    return this.parse(response);
  }

  private request(path: string): Promise<Response> {
    return fetch(`${API_URL}${path}`, { cache: "no-store" });
  }

  private parse(response: Response) {
    if (!response.ok) {
      throw new Error(`API request failed with status ${response.status}`);
    }
    return response.json();
  }
}
