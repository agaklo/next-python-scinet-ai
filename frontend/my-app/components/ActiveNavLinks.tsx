"use client";

import { usePathname } from "next/navigation";
import NavLinkList from "@/components/NavLinkList";

export default function ActiveNavLinks() {
  return <NavLinkList activeHref={usePathname()} />;
}
