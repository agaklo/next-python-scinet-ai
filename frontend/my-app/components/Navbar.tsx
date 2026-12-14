import Link from "next/link";
import { Suspense } from "react";
import ActiveNavLinks from "@/components/ActiveNavLinks";
import NavLinkList from "@/components/NavLinkList";

export default function Navbar() {
  return (
    <header className="w-full border-b border-black/[.08] bg-white dark:border-white/[.145] dark:bg-black">
      <nav className="mx-auto flex h-16 w-full max-w-3xl items-center justify-between px-6 sm:px-16">
        <Link
          href="/"
          className="text-lg font-semibold tracking-tight text-black dark:text-zinc-50"
        >
          Moja Aplikacja
        </Link>
        <Suspense fallback={<NavLinkList activeHref={null} />}>
          <ActiveNavLinks />
        </Suspense>
      </nav>
    </header>
  );
}
