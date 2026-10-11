import { cn } from "@/lib/utils";

function Skeleton({ className, ...props }: React.ComponentProps<"div">) {
  return (
    <div
      className={cn("animate-pulse rounded-md bg-leaf-100/70", className)}
      aria-hidden="true"
      {...props}
    />
  );
}

export { Skeleton };
