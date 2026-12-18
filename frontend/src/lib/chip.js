/** Pill used for filters and tabs: a 44px-tall touch target. */
export const chipClass = (active, solid = false) =>
  `inline-flex items-center min-h-11 px-4 text-sm font-semibold rounded-full border whitespace-nowrap ${
    active
      ? solid ? "bg-primary-500 text-on-primary border-transparent" : "border-fg text-fg"
      : "border-control text-muted"
  }`;
