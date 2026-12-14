import assert from "node:assert/strict";
import { afterEach, describe, it, mock } from "node:test";
import { ArticlesApi } from "./articlesApi.ts";

function mockFetch(status: number, body: unknown = null) {
  return mock.method(globalThis, "fetch", async () =>
    Response.json(body, { status }),
  );
}

afterEach(() => {
  mock.restoreAll();
});

describe("ArticlesApi", () => {
  it("is a singleton", () => {
    assert.equal(ArticlesApi.getInstance(), ArticlesApi.getInstance());
  });

  it("lists articles from the backend root without caching", async () => {
    const articles = [{ id: 1, title: "Supernowa" }];
    const fetchMock = mockFetch(200, articles);

    const result = await ArticlesApi.getInstance().list();

    assert.deepEqual(result, articles);
    assert.deepEqual(fetchMock.mock.calls[0].arguments, [
      "http://127.0.0.1:8000/",
      { cache: "no-store" },
    ]);
  });

  it("gets one article by id", async () => {
    const article = { id: 3, title: "Supernowa" };
    const fetchMock = mockFetch(200, article);

    const result = await ArticlesApi.getInstance().get("3");

    assert.deepEqual(result, article);
    assert.deepEqual(fetchMock.mock.calls[0].arguments, [
      "http://127.0.0.1:8000/items/3",
      { cache: "no-store" },
    ]);
  });

  it("encodes the id so it cannot change the backend path", async () => {
    const fetchMock = mockFetch(404);

    await ArticlesApi.getInstance().get("../search");

    assert.equal(
      fetchMock.mock.calls[0].arguments[0],
      "http://127.0.0.1:8000/items/..%2Fsearch",
    );
  });

  it("returns null for a missing article", async () => {
    mockFetch(404);

    assert.equal(await ArticlesApi.getInstance().get("99"), null);
  });

  it("returns null for an id that is not a number", async () => {
    mockFetch(422);

    assert.equal(await ArticlesApi.getInstance().get("abc"), null);
  });

  it("throws when the backend fails", async () => {
    mockFetch(500);

    await assert.rejects(ArticlesApi.getInstance().list(), {
      message: "API request failed with status 500",
    });
    await assert.rejects(ArticlesApi.getInstance().get("1"), {
      message: "API request failed with status 500",
    });
  });
});
