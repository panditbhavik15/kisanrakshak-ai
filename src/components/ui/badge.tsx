import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const badgeVariants = cva(
  "inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-xs font-medium",
  {
    variants: {
      variant: {
        default: "border-line-strong bg-leaf-50 text-leaf-800",
        low: "border-leaf-200 bg-green-wash text-green-subtle",
        medium: "border-amber-200 bg-amber-wash text-amber-subtle",
        high: "border-orange-200 bg-orange-50 text-orange-700",
        critical: "border-red-200 bg-red-wash text-red-subtle",
        outline: "border-line-strong text-ink-muted",
      },
    },
    defaultVariants: { variant: "default" },
  }
);

function Badge({
  className,
  variant,
  ...props
}: React.ComponentProps<"span"> & VariantProps<typeof badgeVariants>) {
  return <span className={cn(badgeVariants({ variant }), className)} {...props} />;
}

export { Badge, badgeVariants };
