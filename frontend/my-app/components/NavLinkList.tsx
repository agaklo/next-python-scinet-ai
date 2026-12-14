import Link from "next/link";
import { navigationLinks } from "@/models/navigation";

type NavLinkListProps = {
  activeHref: string | null;
};

export default function NavLinkList({ activeHref }: NavLinkListProps) {
  return (
    <ul className="flex gap-1 text-sm font-medium sm:gap-2">
      {navigationLinks.map(({ href, label }) => {
        const isActive = activeHref === href;
        return (
          <li key={href}>
            <Link
              href={href}
              aria-current={isActive ? "page" : undefined}
              className={`rounded-full px-3 py-2 transition-colors ${
                isActive
                  ? "bg-foreground text-background"
                  : "text-zinc-600 hover:bg-black/[.04] dark:text-zinc-400 dark:hover:bg-[#1a1a1a]"
              }`}
            >
              {label}
            </Link>
          </li>
        );
      })}
    </ul>
  );
}
