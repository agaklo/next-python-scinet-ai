import type { ComponentProps } from "react";

const variantClasses = {
  primary:
    "gap-2 bg-foreground text-background hover:bg-[#383838] dark:hover:bg-[#ccc]",
  secondary:
    "border border-solid border-black/[.08] hover:border-transparent hover:bg-black/[.04] dark:border-white/[.145] dark:hover:bg-[#1a1a1a]",
};

type ButtonLinkProps = ComponentProps<"a"> & {
  variant: keyof typeof variantClasses;
  className: string;
};

export default function ButtonLink({
  variant,
  className,
  ...anchorProps
}: ButtonLinkProps) {
  return (
    <a
      className={`flex h-12 w-full items-center justify-center rounded-full px-5 transition-colors ${variantClasses[variant]} ${className}`}
      {...anchorProps}
    />
  );
}
