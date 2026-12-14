import type { ReactNode } from "react";

type CardProps = {
  as?: "div" | "article";
  children: ReactNode;
};

export default function Card({ as: Tag = "div", children }: CardProps) {
  return (
    <Tag className="rounded-2xl border border-black/[.08] p-5 dark:border-white/[.145]">
      {children}
    </Tag>
  );
}
