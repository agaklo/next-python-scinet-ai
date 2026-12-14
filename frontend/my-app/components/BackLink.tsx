import Link from "next/link";

export default function BackLink() {
  return (
    <Link
      href="/"
      className="self-start rounded-full px-3 py-2 text-sm font-medium text-zinc-600 transition-colors hover:bg-black/[.04] dark:text-zinc-400 dark:hover:bg-[#1a1a1a]"
    >
      ← Wszystkie artykuły
    </Link>
  );
}
